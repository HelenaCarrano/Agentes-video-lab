#!/usr/bin/env python3
"""Amostras de voz: a MESMA frase em várias vozes, para quem aprova escolher de ouvido (antes da narração inteira).

Uso:
    python ferramentas/amostras-de-voz.py --listar                      # vozes da conta (catálogo e clones)
    python ferramentas/amostras-de-voz.py "Frase do gancho do roteiro." --vozes "Voz A" "Voz B" "Voz C" --saida som/amostras
        sem --gerar: só mostra o custo. Com --gerar: gera, registra em gastos.md e junta tudo em comparar.mp3
        (cada voz anunciada por um bip, na ordem da lista).

Dicas que funcionaram:
- Use a frase mais difícil do roteiro (o gancho, um termo técnico, o nome da marca), não "olá, tudo bem".
- 3 ou 4 vozes, no mesmo modelo e com as mesmas marcações de emoção ([excited], [curious]...) que a narração vai ter.
- Voz de catálogo costuma ganhar de clone feito com áudio curto (fino, sem entonação).
- Voz de pessoa real só com autorização clara da própria pessoa (guia/02-regras.md, regra 12).
"""
import argparse, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import creditos, eleven, ff, pede_ok, registrar_gasto, sem_marca, vozes  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frase", nargs="?")
    ap.add_argument("--vozes", nargs="+", default=[])
    ap.add_argument("--saida", default="som/amostras")
    ap.add_argument("--modelo", default="eleven_v4")
    ap.add_argument("--estabilidade", type=float, default=0.45)
    ap.add_argument("--gastos", default="gastos.md")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--gerar", action="store_true")
    a = ap.parse_args()

    if a.listar:
        c = eleven()
        for v in c.voices.get_all().voices:
            rot = ", ".join(f"{k}: {x}" for k, x in (v.labels or {}).items())
            print(f"- {v.name}  [{v.category}]  {rot}")
        return
    if not a.frase or not a.vozes:
        sys.exit("Passe a frase e --vozes (veja --listar).")

    n = len(sem_marca(a.frase))
    pede_ok(a.gerar, f"{len(a.vozes)} vozes × {n} caracteres ≈ {len(a.vozes) * n} caracteres ({a.modelo}).")

    from elevenlabs import VoiceSettings
    c = eleven()
    ids = vozes(c)
    faltam = [v for v in a.vozes if v not in ids]
    if faltam:
        sys.exit(f"Não estão na conta: {', '.join(faltam)}. Rode --listar.")
    pasta = pathlib.Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    antes, _ = creditos(c)
    feitos = []
    for nome in a.vozes:
        dst = pasta / (re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-") + ".mp3")
        if not dst.exists():
            audio = c.text_to_speech.convert(voice_id=ids[nome], model_id=a.modelo, text=a.frase, language_code="pt",
                                             voice_settings=VoiceSettings(stability=a.estabilidade, similarity_boost=0.85))
            dst.write_bytes(b"".join(audio))  # junta antes de gravar: erro da API não deixa arquivo vazio
        feitos.append(dst)
        print("ok", dst)
    # comparar.mp3: bip, voz 1, bip bip, voz 2... (para ouvir em sequência)
    lista = pasta / "_lista.txt"
    partes = []
    for i, f in enumerate(feitos, 1):
        bip = pasta / f"_bip{i}.wav"
        ff("-f", "lavfi", "-i", "sine=frequency=880:duration=0.12:sample_rate=44100", "-af",
           f"volume=0.3,apad=whole_dur=0.3,aloop=loop={i - 1}:size={int(0.3 * 44100)},apad=pad_dur=0.4", "-ac", "1", bip)
        wav = f.with_suffix(".wav")
        ff("-i", f, "-ar", "44100", "-ac", "1", wav)
        partes += [bip, wav]
    lista.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in partes), encoding="utf-8")
    ff("-f", "concat", "-safe", "0", "-i", lista, "-c:a", "libmp3lame", "-q:a", "3", pasta / "comparar.mp3")
    depois, limite = creditos(c)
    gasto = f"{depois - antes} caracteres" if antes is not None and depois is not None else f"~{len(a.vozes) * n} caracteres"
    print(f"\ncomparar.mp3 em {pasta} (ordem: {', '.join(a.vozes)}). Gasto: {gasto}" + (f" · conta: {depois} de {limite}" if limite else ""))
    registrar_gasto(a.gastos, f"Amostras de voz ({len(a.vozes)} vozes, mesma frase)", a.modelo, f"{len(a.vozes)} × ~{n // 15} s", gasto, pasta)


if __name__ == "__main__":
    main()
