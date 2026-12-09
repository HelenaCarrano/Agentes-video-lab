#!/usr/bin/env python3
"""Narração numa LEITURA ÚNICA (o texto inteiro de uma vez), cortada por cena no ponto mais silencioso.

Quando usar: vídeo curto (até ~45 s), em que a entonação precisa correr do começo ao fim como uma fala só.
Para vídeo longo, um bloco por cena com contexto (narracao-com-tempos.py) é mais barato de corrigir.
As duas ferramentas escrevem o MESMO tempos.json, então a animação não muda.

Uso:
    python ferramentas/narracao-leitura-unica.py roteiro-falas.txt --voz "Nome" --saida som/narracao
        sem --gerar: mostra o custo e para.  --gerar: gera --leituras (padrão 2) leituras do texto inteiro.
    ... --usar t2                    monta com a leitura 2 (ouça as duas: a escolha é de quem aprova)
    ... --a-partir 5 --gerar         refaz da cena 5 até o fim, com as cenas de antes como contexto (trocou o texto
                                     do final? a história continua igual e só o fim muda, sem quebra de tom)
    ... --minimo 2=3.2,6=9.6         tempo mínimo de tela por cena (s); a sobra vira silêncio NO FIM da cena
    ... --cortar 5                   monta sem a cena 5 (fica com duração zero no tempos.json)
Saída: <saida>/leituras/*.mp3|json, <saida>/narracao.wav (pico 0,95, sem compressor) e <saida>/tempos.json.

O que aprendemos (guia/07-animacao.md):
- marcações de emoção do eleven_v4 ([excited], [dramatic pause]...) dão a entonação; não são faladas;
- o parâmetro speed do v4 quase não muda nada; esticar o áudio deforma palavras curtas;
- a ElevenLabs às vezes corta o fim: a última cena vai até o fim do arquivo e o nível final é conferido;
- pausa inventada no meio da frase soa falsa: tempo extra vai no fim da cena (--minimo).
"""
import argparse, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import SR, creditos, eleven, grava_wav, pcm, pede_ok, registrar_gasto, sem_marca, vozes  # noqa: E402


def blocos_do_roteiro(caminho):
    texto = pathlib.Path(caminho).read_text(encoding="utf-8")
    return [" ".join(b.split()) for b in re.split(r"\n\s*\n", texto) if b.strip() and not b.strip().startswith("#")]


def nome_leitura(de, tom):
    return f"leitura-{tom}" if de == 1 else f"leitura-de-{de:02d}-{tom}"


def gerar(blocos, de, pasta, a):
    from elevenlabs import VoiceSettings
    c = eleven()
    ids = vozes(c)
    if a.voz not in ids:
        sys.exit(f"Voz '{a.voz}' não está na conta. Vozes: {', '.join(sorted(ids))}")
    antes, _ = creditos(c)
    texto = " ".join(blocos[de - 1:])
    contexto = sem_marca(" ".join(blocos[:de - 1])) or None
    for k in range(1, a.leituras + 1):
        base = pasta / nome_leitura(de, f"t{k}")
        if base.with_suffix(".mp3").exists():
            continue
        r = c.text_to_speech.convert_with_timestamps(
            voice_id=ids[a.voz], model_id=a.modelo, text=texto, language_code="pt", previous_text=contexto,
            voice_settings=VoiceSettings(stability=a.estabilidade, similarity_boost=0.85))
        import base64
        base.with_suffix(".mp3").write_bytes(base64.b64decode(r.audio_base_64))
        al = r.alignment
        base.with_suffix(".json").write_text(json.dumps({"blocos": blocos[de - 1:], "chars": al.characters, "ini": al.character_start_times_seconds,
                                                         "fim": al.character_end_times_seconds}, ensure_ascii=False), encoding="utf-8")
        print("ok", base.with_suffix(".mp3"))
    depois, limite = creditos(c)
    n = len(sem_marca(texto)) * a.leituras
    gasto = f"{depois - antes} caracteres" if antes is not None and depois is not None and depois > antes else f"~{n} caracteres"
    registrar_gasto(a.gastos, f"Narração em leitura única (cenas {de}–{len(blocos)}), {a.leituras} leituras", a.modelo,
                    f"~{n // a.leituras // 15} s cada", gasto, pasta)


def palavras_da_leitura(arq_json, blocos, de, ate):
    """alinhamento por caractere → palavras (sem as [marcações]), cada uma com a cena a que pertence.
    Só as cenas de..ate-1 vêm desta leitura; o que vem depois foi refeito em outra (--a-partir)."""
    al = json.loads(pathlib.Path(arq_json).read_text(encoding="utf-8"))
    lidos = al.get("blocos") or blocos[de - 1:]  # o texto com que a leitura foi gerada
    for n in range(de, ate):
        if sem_marca(lidos[n - de]).split() != sem_marca(blocos[n - 1]).split():
            sys.exit(f"{arq_json}: o texto da cena {n} mudou depois de gerar. Refaça com --a-partir {n} --gerar.")
    ws, cur, dentro = [], "", False
    for ch, a0, a1 in zip(al["chars"], al["ini"], al["fim"]):
        if ch == "[":
            dentro = True
        if dentro:
            dentro = ch != "]"
            continue
        if ch.isspace():
            if cur:
                ws.append({"w": cur, "ini": w0, "fim": w1})
                cur = ""
            continue
        if not cur:
            w0 = a0
        cur += ch
        w1 = a1
    if cur:
        ws.append({"w": cur, "ini": w0, "fim": w1})
    k = 0
    for i, b in enumerate(lidos):
        for _ in sem_marca(b).split():
            if k >= len(ws):
                sys.exit(f"{arq_json}: o alinhamento tem menos palavras que o texto lido.")
            ws[k]["cena"] = de + i  # cenas >= ate ficam marcadas, mas não são usadas desta leitura
            k += 1
    if k != len(ws):
        sys.exit(f"{arq_json}: {len(ws)} palavras no áudio e {k} no texto lido.")
    return ws


def montar(blocos, pasta, saida, a):
    import numpy as np
    n_cenas = len(blocos)
    cortar = {int(x) for x in a.cortar.split(",") if x.strip()}
    minimo = {int(k): float(v) for k, v in (p.split("=") for p in a.minimo.split(",") if p.strip())}
    # de onde vem cada cena: a leitura mais recente que a cobre
    fontes = sorted({1} | {int(m[1]) for m in (re.search(r"leitura-de-(\d+)-", f.name) for f in pasta.glob("leitura-de-*.json")) if m})
    origem = {n: max(d for d in fontes if d <= n) for n in range(1, n_cenas + 1)}
    leituras = {}
    for d in set(origem.values()):
        base = pasta / nome_leitura(d, a.usar)
        if not base.with_suffix(".mp3").exists():
            sys.exit(f"Falta {base.with_suffix('.mp3')}. Rode com --gerar (depois do ok do custo).")
        x = pcm(base.with_suffix(".mp3"))
        ate = min([f for f in fontes if f > d] or [n_cenas + 1])
        ws = palavras_da_leitura(base.with_suffix(".json"), blocos, d, ate)
        fim_db = 20 * np.log10(np.sqrt(np.mean(x[-int(0.15 * SR):] ** 2)) + 1e-9)
        if fim_db > -40:
            print(f"ATENÇÃO {base.name}: ainda há som no fim do arquivo ({fim_db:.0f} dB). A última palavra pode ter sido cortada: confira.")

        def quieto(t0, t1, x=x):
            i0, i1 = int(t0 * SR), int(t1 * SR)
            if i1 - i0 < int(0.03 * SR):
                return (t0 + t1) / 2
            e = np.convolve(x[i0:i1] ** 2, np.ones(int(0.01 * SR)), "same")
            return (i0 + int(np.argmin(e))) / SR

        cortes = {}
        for n in range(d, ate):
            pal = [w for w in ws if w["cena"] == n]
            prox = next((w for w in ws if w["cena"] > n), None)
            ant = next((w for w in reversed(ws) if w["cena"] < n), None)
            ini = quieto(ant["fim"], pal[0]["ini"]) if ant else max(0.0, pal[0]["ini"] - 0.05)
            fim = quieto(pal[-1]["fim"], prox["ini"]) if prox else len(x) / SR  # a última vai até o fim do arquivo
            cortes[n] = (ini, fim, pal)
        leituras[d] = (x, cortes)

    pedacos, cenas, pos = [], [], a.entrada
    for n in range(1, n_cenas + 1):
        if n in cortar:
            cenas.append({"cena": n, "ini": round(pos, 3), "fim": round(pos, 3), "texto": "", "palavras": []})
            continue
        x, cortes = leituras[origem[n]]
        t0, t1, pal = cortes[n]
        # cena que termina antes de uma troca de leitura: corta logo depois da última palavra
        if n + 1 <= n_cenas and origem.get(n + 1) != origem[n]:
            t1 = min(t1, pal[-1]["fim"] + 0.3)
        seg = x[int(t0 * SR):int(t1 * SR)].copy()
        r = int(0.01 * SR)
        seg[:r] *= np.linspace(0, 1, r)
        seg[-r:] *= np.linspace(1, 0, r)
        ini_cena = 0.0 if not cenas else pos
        ws = [{"w": w["w"], "ini": round(pos + w["ini"] - t0, 3), "fim": round(pos + w["fim"] - t0, 3)} for w in pal]
        pedacos.append((pos, seg))
        ultima = all(m in cortar for m in range(n + 1, n_cenas + 1))
        fim = ws[-1]["fim"] + a.cauda if ultima else pos + len(seg) / SR + a.respiro
        fim = max(fim, ini_cena + minimo.get(n, 0))
        cenas.append({"cena": n, "ini": round(ini_cena, 3), "fim": round(fim, 3), "texto": sem_marca(blocos[n - 1]), "palavras": ws})
        pos = fim
    total = pos
    voz = np.zeros(int(total * SR) + SR, np.float32)
    for ini, seg in pedacos:
        i = int(ini * SR)
        voz[i:i + len(seg)] += seg
    voz = voz[:int(total * SR)]
    voz *= 0.95 / max(1e-6, np.max(np.abs(voz)))  # só ganho: compressor deixa a voz achatada
    grava_wav(voz, saida / "narracao.wav")
    (saida / "tempos.json").write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in cenas:
        print(f"cena {c['cena']:2d}  {c['ini']:6.2f} – {c['fim']:6.2f}  (leitura {origem[c['cena']]})  {c['texto'][:55]}")
    print(f"total: {total:.2f} s  →  {saida / 'tempos.json'} e {saida / 'narracao.wav'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roteiro")
    ap.add_argument("--voz", required=True)
    ap.add_argument("--saida", default="som/narracao")
    ap.add_argument("--modelo", default="eleven_v4")
    ap.add_argument("--estabilidade", type=float, default=0.35, help="menor = mais expressiva")
    ap.add_argument("--leituras", type=int, default=2)
    ap.add_argument("--usar", default="t1")
    ap.add_argument("--a-partir", type=int, default=1, dest="de")
    ap.add_argument("--entrada", type=float, default=1.0, help="silêncio antes da primeira fala (s)")
    ap.add_argument("--respiro", type=float, default=0.35)
    ap.add_argument("--cauda", type=float, default=2.8, help="depois da última fala (cartela) (s)")
    ap.add_argument("--minimo", default="")
    ap.add_argument("--cortar", default="")
    ap.add_argument("--gastos", default="gastos.md")
    ap.add_argument("--gerar", action="store_true")
    a = ap.parse_args()

    blocos = blocos_do_roteiro(a.roteiro)
    saida = pathlib.Path(a.saida).resolve()
    pasta = saida / "leituras"
    pasta.mkdir(parents=True, exist_ok=True)
    if not 1 <= a.de <= len(blocos):
        sys.exit(f"--a-partir entre 1 e {len(blocos)}")
    faltam = [k for k in range(1, a.leituras + 1) if not (pasta / (nome_leitura(a.de, f"t{k}") + ".mp3")).exists()]
    if faltam:
        n = len(sem_marca(" ".join(blocos[a.de - 1:])))
        pede_ok(a.gerar, f"{len(blocos)} cenas · leitura a partir da cena {a.de} · {len(faltam)} leitura(s) × {n} caracteres ≈ {len(faltam) * n} caracteres")
        gerar(blocos, a.de, pasta, a)
    montar(blocos, pasta, saida, a)


if __name__ == "__main__":
    main()
