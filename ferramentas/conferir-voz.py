#!/usr/bin/env python3
"""Confere uma narração gerada ANTES de ela entrar no vídeo: o texto saiu inteiro? o fim foi cortado?

Uso:
    python ferramentas/conferir-voz.py som/narracao/narracao.wav --roteiro roteiro-falas.txt
    python ferramentas/conferir-voz.py som/narracao/blocos/bloco-07.mp3 --texto "A frase que devia estar aí."
        [--scribe]   transcreve com o ElevenLabs Scribe (melhor em português; gasta um pouco de crédito da conta)
                     sem ele, usa o faster-whisper local (pip install faster-whisper), que não gasta nada

Mostra: quanto do texto foi reconhecido, as palavras que faltam, se as ÚLTIMAS palavras do texto estão no fim do
áudio e se ainda há som no último instante do arquivo (sinal de que a geração cortou a última palavra).
Nome de marca e termo estrangeiro costumam sair errados na transcrição mesmo com a pronúncia certa: a palavra final
sobre a voz é do ouvido de quem aprova.
"""
import argparse, pathlib, re, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import SR, eleven, pcm, sem_marca  # noqa: E402


def norm(t):
    t = unicodedata.normalize("NFD", sem_marca(t).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


def transcrever(audio, scribe):
    if scribe:
        c = eleven()
        with open(audio, "rb") as fh:
            r = c.speech_to_text.convert(file=fh, model_id="scribe_v1", language_code="por")
        return r.text
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Instale o faster-whisper (pip install faster-whisper) ou use --scribe.")
    m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(str(audio), language="pt")
    return " ".join(s.text for s in segs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--roteiro", help="arquivo com as falas (um bloco por parágrafo)")
    ap.add_argument("--texto", help="o texto esperado, direto")
    ap.add_argument("--scribe", action="store_true")
    a = ap.parse_args()
    if not (a.roteiro or a.texto):
        sys.exit("Passe --roteiro ou --texto.")
    esperado = a.texto or pathlib.Path(a.roteiro).read_text(encoding="utf-8")
    esperado = "\n".join(l for l in esperado.splitlines() if not l.strip().startswith("#"))
    ouvido = transcrever(a.audio, a.scribe)
    e, o = norm(esperado), norm(ouvido)

    # alinhamento simples: quais palavras esperadas aparecem, em ordem
    import difflib
    sm = difflib.SequenceMatcher(a=e, b=o, autojunk=False)
    achadas = sum(b.size for b in sm.get_matching_blocks())
    faltam = [" ".join(e[i1:i2]) for tag, i1, i2, _, _ in sm.get_opcodes() if tag in ("delete", "replace")]
    pct = 100 * achadas / max(1, len(e))
    print(f"transcrição: {ouvido.strip()}\n")
    print(("OK       " if pct >= 95 else "ATENÇÃO  ") + f"{pct:.0f}% das palavras reconhecidas ({achadas} de {len(e)}; alvo ≥ 95%)")
    if faltam:
        print("         diferenças: " + " · ".join(faltam[:12]) + (" …" if len(faltam) > 12 else ""))
        print("         (nome de marca e termo estrangeiro erram na transcrição: ouça antes de regerar)")
    fim_e, fim_o = e[-3:], o[-6:]
    fim_ok = all(w in fim_o for w in fim_e)
    print(("OK       " if fim_ok else "ATENÇÃO  ") + f"fim do texto no fim do áudio: esperado \"{' '.join(fim_e)}\", ouvido \"{' '.join(o[-3:])}\"")
    import numpy as np
    x = pcm(a.audio)
    fim_db = 20 * np.log10(np.sqrt(np.mean(x[-int(0.15 * SR):] ** 2)) + 1e-9)
    print(("OK       " if fim_db <= -40 else "ATENÇÃO  ") + f"nível nos últimos 0,15 s: {fim_db:.0f} dB" + ("" if fim_db <= -40 else " (ainda tem som: a última palavra pode ter sido cortada)"))
    print("\nNão dá para avaliar aqui: timbre, naturalidade e entonação. Quem aprova ouve.")
    sys.exit(0 if pct >= 95 and fim_ok and fim_db <= -40 else 1)


if __name__ == "__main__":
    main()
