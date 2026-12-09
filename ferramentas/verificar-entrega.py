#!/usr/bin/env python3
"""Revisão técnica de um vídeo final (passo 09 do fluxo). Mostra OK / ATENÇÃO por item.

Uso:
    python ferramentas/verificar-entrega.py video.mp4 [mais.mp4 ...] [--formato 9:16] [--fps 30]

Confere:
  - quadro num formato de entrega conhecido (16:9 1920×1080, 9:16 1080×1920, 4:5 1080×1350, 1:1 1080×1080), ou o
    pedido em --formato / --largura --altura; e q/s;
  - H.264 em yuv420p com faixa de TV (yuvj420p / faixa "pc" sai lavado ou estourado em alguns apps);
  - cor BT.709 marcada nas TRÊS etiquetas (matriz, primárias e transferência);
  - áudio AAC 48 kHz, volume −14 LUFS ±1 e pico ≤ −1 dBFS;
  - quadros pretos e trechos parados (> 1 s);
  - faststart (começa a tocar antes de baixar tudo).
Sai com código 1 se algo exigir atenção. Um aviso só é aceitável se você souber dizer por quê (ex.: corte para
uma cartela escura). Não se acostume a ignorar avisos.
"""
import argparse, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import ff_log, loudness, sonda  # noqa: E402

FORMATOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080)}


def conferir(video, a):
    ruim = 0

    def item(ok, texto):
        nonlocal ruim
        print(("OK       " if ok else "ATENÇÃO  ") + texto)
        ruim += 0 if ok else 1

    print(f"── {video}")
    info = sonda(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"].get("duration", 0))
    item(dur > 0, f"duração {dur:.1f} s")
    if not v:
        item(False, "sem vídeo")
        return 1
    w, h = int(v["width"]), int(v["height"])
    if a.largura and a.altura:
        esperado = {f"{a.largura}x{a.altura}": (a.largura, a.altura)}
    elif a.formato:
        esperado = {a.formato: FORMATOS[a.formato]}
    else:
        esperado = FORMATOS
    nome = next((k for k, wh in esperado.items() if wh == (w, h)), None)
    item(nome is not None, f"quadro {w}x{h}" + (f" ({nome})" if nome else f" (esperado: {', '.join(f'{x}x{y}' for x, y in esperado.values())})"))
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    item(abs(fps - a.fps) < 0.05, f"{fps:.2f} q/s")
    pix, faixa = v.get("pix_fmt", "?"), v.get("color_range", "?")
    item(v.get("codec_name") == "h264" and pix == "yuv420p" and faixa == "tv",
         f"H.264 {pix}, faixa {faixa}" + ("" if pix == "yuv420p" and faixa == "tv" else "  → reexporte com ferramentas/exportar.py (faixa de TV)"))
    cores = (v.get("color_space", "?"), v.get("color_primaries", "?"), v.get("color_transfer", "?"))
    item(all(c == "bt709" for c in cores), f"cor {'/'.join(cores)}" + ("" if all(c == "bt709" for c in cores) else "  → precisa bt709/bt709/bt709 (render com --color-space=bt709 e exportar.py)"))
    if au:
        item(au.get("codec_name") == "aac" and au.get("sample_rate") == "48000", f"áudio {au.get('codec_name')} {au.get('sample_rate')} Hz")
        lufs, pico = loudness(video)
        if lufs is not None:
            item(abs(lufs + 14) <= 1, f"volume {lufs:.1f} LUFS (alvo −14 ±1)")
        if pico is not None:
            item(pico <= -1.0, f"pico {pico:.1f} dBFS (limite −1)")
    else:
        item(False, "SEM áudio")
    s = ff_log("-i", video, "-vf", "blackdetect=d=0.1:pix_th=0.1,freezedetect=n=-55dB:d=1.0", "-an", "-f", "null", "-")
    pretos = re.findall(r"black_start:([\d.]+)", s)
    parados = re.findall(r"freeze_start: ([\d.]+)", s)
    item(len(pretos) <= 1, f"quadros pretos: {len(pretos)}" + (f" em {', '.join(pretos[:6])} s" if pretos else ""))
    item(len(parados) == 0, f"trechos parados > 1 s: {len(parados)}" + (f" em {', '.join(parados[:6])} s" if parados else ""))
    with open(video, "rb") as f:
        cab = f.read(65536)
    item(cab.find(b"moov") != -1, "faststart (começa a tocar antes de baixar tudo)")
    print("Tudo certo.\n" if not ruim else f"{ruim} item(ns) pedem atenção.\n")
    return ruim


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--formato", choices=FORMATOS)
    ap.add_argument("--largura", type=int)
    ap.add_argument("--altura", type=int)
    ap.add_argument("--fps", type=float, default=30)
    a = ap.parse_args()
    ruim = sum(conferir(v, a) for v in a.videos)
    sys.exit(1 if ruim else 0)


if __name__ == "__main__":
    main()
