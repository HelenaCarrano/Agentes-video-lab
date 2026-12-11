#!/usr/bin/env python3
"""Narração com o tempo de cada palavra, para animar preso à voz (guia/07-animacao.md).

Lê um roteiro com UM BLOCO POR CENA (blocos separados por linha em branco), gera cada bloco na ElevenLabs com o
texto anterior e o seguinte como contexto (a entonação continua de um bloco para o outro), e monta:
    <saida>/blocos/bloco-XX.mp3 + .json   o áudio e o alinhamento por caractere de cada bloco
    <saida>/narracao.wav                  os blocos em sequência, com um respiro entre eles
    <saida>/tempos.json                   [{cena, ini, fim, texto, palavras: [{w, ini, fim}]}]  → motion/src/

Uso:
    python ferramentas/narracao-com-tempos.py roteiro-falas.txt --voz "Nome da voz" --saida som/narracao
        sem --gerar: só mostra os caracteres de cada bloco e o total (o custo). NÃO gasta nada.
    ... --gerar            gera os blocos que ainda não existem (gasta créditos: só com o ok de quem aprova)
    ... --cortar 11,13     remonta SEM esses blocos, sem gerar nada: eles ficam no tempos.json com duração zero
                           (a animação continua com os mesmos números de cena)
Trocou o texto de um bloco? Apague só o bloco-XX.mp3/.json dele e rode com --gerar: só ele é refeito.

Precisa: pip install elevenlabs python-dotenv · ELEVENLABS_API_KEY no ambiente ou num .env · ffmpeg no PATH.
Depois de gerar, confira: python ferramentas/conferir-voz.py <saida>/narracao.wav --roteiro roteiro-falas.txt
Marcações de emoção do eleven_v4 ([curious], [excited]...) não são faladas e saem do alinhamento.
"""
import argparse, base64, json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import FF, MARCA, SR, creditos, duracao, eleven, registrar_gasto, vozes  # noqa: E402


def blocos_do_roteiro(caminho):
    texto = pathlib.Path(caminho).read_text(encoding="utf-8")
    return [" ".join(b.split()) for b in re.split(r"\n\s*\n", texto) if b.strip() and not b.strip().startswith("#")]


def palavras(al, t0):
    """alinhamento por caractere → palavras com início e fim (s), pulando as [marcações]"""
    ws, cur, dentro = [], "", False
    for ch, a0, a1 in zip(al["chars"], al["ini"], al["fim"]):
        if ch == "[":
            dentro = True
        if dentro:
            dentro = ch != "]"
            continue
        if ch.isspace():
            if cur:
                ws.append({"w": cur, "ini": round(t0 + w0, 3), "fim": round(t0 + w1, 3)})
                cur = ""
            continue
        if not cur:
            w0 = a0
        cur += ch
        w1 = a1
    if cur:
        ws.append({"w": cur, "ini": round(t0 + w0, 3), "fim": round(t0 + w1, 3)})
    return ws


def gerar(blocos, pasta, voz_nome, modelo, estabilidade):
    """gera os blocos que faltam; devolve (gasto, caracteres)"""
    from elevenlabs import VoiceSettings
    c = eleven()
    ids = vozes(c)
    if voz_nome not in ids:
        sys.exit(f"Voz '{voz_nome}' não está na conta. Vozes: {', '.join(sorted(ids))}")
    antes, _ = creditos(c)
    feitos = 0
    for i, txt in enumerate(blocos):
        mp3, js = pasta / f"bloco-{i + 1:02d}.mp3", pasta / f"bloco-{i + 1:02d}.json"
        if mp3.exists():
            continue
        r = c.text_to_speech.convert_with_timestamps(
            voice_id=ids[voz_nome], model_id=modelo, text=txt, language_code="pt",
            previous_text=MARCA.sub("", blocos[i - 1]) if i else None,
            next_text=MARCA.sub("", blocos[i + 1]) if i + 1 < len(blocos) else None,
            voice_settings=VoiceSettings(stability=estabilidade, similarity_boost=0.85))
        mp3.write_bytes(base64.b64decode(r.audio_base_64))
        a = r.alignment
        js.write_text(json.dumps({"chars": a.characters, "ini": a.character_start_times_seconds, "fim": a.character_end_times_seconds},
                                 ensure_ascii=False), encoding="utf-8")
        print(f"bloco {i + 1:02d} gerado ({len(txt)} caracteres)", flush=True)
        feitos += len(MARCA.sub("", txt))
    depois, limite = creditos(c)
    gasto = f"{depois - antes} caracteres" if antes is not None and depois is not None and depois > antes else f"~{feitos} caracteres"
    print(f"gasto: {gasto}" + (f" · conta: {depois} de {limite}" if limite else ""))
    return gasto, feitos


def montar(blocos, pasta, saida, respiro, cortar):
    cenas, t0, lista = [], 0.0, []
    for i, txt in enumerate(blocos, 1):
        if i in cortar:  # fica no JSON com duração zero, no mesmo instante em que a próxima fala começa
            cenas.append({"cena": i, "ini": round(t0, 3), "fim": round(t0, 3), "texto": "", "palavras": []})
            continue
        mp3, js = pasta / f"bloco-{i:02d}.mp3", pasta / f"bloco-{i:02d}.json"
        if not mp3.exists():
            sys.exit(f"Falta {mp3}. Rode com --gerar (depois do ok do custo).")
        dur = duracao(mp3)
        al = json.loads(js.read_text(encoding="utf-8"))
        cenas.append({"cena": i, "ini": round(t0, 3), "fim": round(t0 + dur, 3), "texto": MARCA.sub("", txt), "palavras": palavras(al, t0)})
        lista.append(mp3)
        t0 += dur + respiro
    fim_fala = round(t0 - respiro, 3)
    for c in reversed(cenas):  # cortadas depois da última fala: coladas no fim dela
        if c["palavras"]:
            break
        c["ini"] = c["fim"] = fim_fala
    silencio = pasta / "_respiro.wav"
    subprocess.run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(respiro), str(silencio)], check=True)
    lst = pasta / "_lista.txt"
    with open(lst, "w", encoding="utf-8") as fh:
        for p in lista:
            wav = p.with_suffix(".wav")
            subprocess.run([FF, "-v", "error", "-y", "-i", str(p), "-ar", str(SR), "-ac", "1", str(wav)], check=True)
            fh.write(f"file '{wav.as_posix()}'\nfile '{silencio.as_posix()}'\n")
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "pcm_s16le", str(saida / "narracao.wav")], check=True)
    (saida / "tempos.json").write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in cenas:
        print(f"cena {c['cena']:2d}  {c['ini']:7.2f} – {c['fim']:7.2f}  {c['texto'][:60]}")
    print(f"total da fala: {round(t0 - respiro, 2)} s  →  {saida / 'tempos.json'} e {saida / 'narracao.wav'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roteiro")
    ap.add_argument("--voz", required=True, help="nome da voz na conta ElevenLabs (catálogo ou clone autorizado)")
    ap.add_argument("--saida", default="som/narracao")
    ap.add_argument("--modelo", default="eleven_v4")
    ap.add_argument("--estabilidade", type=float, default=0.45, help="menor = mais expressiva e mais variável")
    ap.add_argument("--respiro", type=float, default=0.35, help="silêncio entre blocos (s)")
    ap.add_argument("--gastos", default="gastos.md", help="onde registrar o gasto")
    ap.add_argument("--gerar", action="store_true", help="gera o que falta (GASTA créditos)")
    ap.add_argument("--cortar", default="", help="blocos a deixar de fora na montagem, ex.: 11,13")
    a = ap.parse_args()

    blocos = blocos_do_roteiro(a.roteiro)
    saida = pathlib.Path(a.saida).resolve()  # caminhos absolutos: a lista do concat do ffmpeg é relativa à própria lista
    pasta = saida / "blocos"
    pasta.mkdir(parents=True, exist_ok=True)
    cortar = {int(x) for x in a.cortar.split(",") if x.strip()}
    faltam = [i for i in range(len(blocos)) if not (pasta / f"bloco-{i + 1:02d}.mp3").exists() and i + 1 not in cortar]
    custo = sum(len(MARCA.sub("", blocos[i])) for i in faltam)
    print(f"{len(blocos)} blocos · faltam {len(faltam)} · ~{custo} caracteres a gerar (as [marcações] podem contar também)")
    if faltam and not a.gerar:
        sys.exit("Nada foi gerado. Mostre o custo a quem aprova e rode de novo com --gerar.")
    if faltam:
        gasto, n = gerar(blocos, pasta, a.voz, a.modelo, a.estabilidade)
        registrar_gasto(a.gastos, f"Narração, {len(faltam)} bloco(s) com tempo por palavra", a.modelo, f"~{n // 15} s", gasto, pasta)
    montar(blocos, pasta, saida, a.respiro, cortar)


if __name__ == "__main__":
    main()
