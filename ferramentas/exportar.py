#!/usr/bin/env python3
"""Gera as entregas a partir do render bruto do Remotion, com os padrões do fluxo.

Uso:
    python ferramentas/exportar.py render.mp4 pasta-de-entrega --nome meu-video
        [--sem-legenda render-sem-legenda.mp4]   a mesma versão sem a legenda de baixo (par padrão de redes sociais)
        [--vertical render-9x16.mp4]             versão vertical de um vídeo horizontal
        [--marca marca.png]                      marca d'água (PNG transparente) no canto superior direito
        [--marca-margem 14:44]                   distância da borda direita : do topo, em px
        [--marca-largura 84]                     redimensiona a marca para esta largura (px)
        [--acelerar 1.05]                        acelera tudo sem mudar o tom da voz (até 1.05 não se percebe)
        [--capa 12.5]                            segundo da capa (padrão: 40% da duração)

Cria na pasta de entrega, para cada versão (mestre, sem-legenda, vertical-9x16):
    <nome>-<versão>.mp4   H.264 High, CRF 17 (vertical 20), yuv420p em faixa de TV, BT.709 marcado nas três etiquetas,
                          AAC 48 kHz, +faststart, −14 LUFS / pico ≤ −1 dBTP (volume em duas passadas)
e também <nome>-mestre.mp4.sha256, <nome>-leve.mp4 (lado menor 720 px, para mandar no celular) e <nome>-capa.png.
No fim roda o verificar-entrega.py em tudo. Precisa de um ffmpeg completo (o do Remotion é reduzido).
"""
import argparse, functools, hashlib, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import FF, duracao, loudness, sonda  # noqa: E402

# etiqueta a cor nos próprios quadros (só as opções de saída não bastam: o encoder herda "unknown" do filtro)
MARCAR = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
print = functools.partial(print, flush=True)  # noqa: A001 (a ordem do log com o subprocess no fim)
COR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def roda(args):
    r = subprocess.run([FF, "-hide_banner", "-nostdin", "-y", *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg falhou:\n" + r.stderr[-1500:])


def tem_rubberband():
    r = subprocess.run([FF, "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return " rubberband " in r.stdout


def audio_base(acelerar):
    if not acelerar or abs(acelerar - 1) < 1e-6:
        return "anull"
    if tem_rubberband():
        return f"rubberband=tempo={acelerar}:pitchq=quality:formant=preserved"
    print("  (ffmpeg sem rubberband: usando atempo, qualidade um pouco menor)")
    return f"atempo={acelerar}"


def codificar(entrada, saida, crf, a, escala=None):
    """um arquivo de entrega: vídeo em faixa de TV + cor marcada, marca d'água, aceleração e volume −14 LUFS"""
    ab = audio_base(a.acelerar)
    # 1ª passada: mede o volume já com a aceleração; 2ª: ganho exato + limitador que não sobe o ganho sozinho
    teste = str(saida) + ".medida.wav"
    roda(["-i", entrada, "-vn", "-af", ab, "-ac", "2", "-ar", "48000", teste])
    lufs, _ = loudness(teste)
    os.remove(teste)
    ganho = -14.0 - lufs if lufs is not None else 0.0
    af = f"{ab},aresample=192000,volume={ganho:.2f}dB,alimiter=limit=0.8:attack=2:release=60:level=disabled,aresample=48000"

    v = "[0:v]"
    cadeia = []
    if a.acelerar and abs(a.acelerar - 1) > 1e-6:
        cadeia.append(f"setpts=PTS/{a.acelerar},fps=30")
    if escala:
        cadeia.append(f"scale={escala}:flags=lanczos")
    # yuvj420p (faixa cheia) do render vira yuv420p em faixa de TV e matriz BT.709: sem isso alguns apps mostram a imagem lavada
    cadeia.append("scale=out_range=tv:out_color_matrix=bt709,format=yuv420p")  # o Remotion sem --color-space grava em BT.601
    grafo = f"{v}{','.join(cadeia)}[base]"
    entradas = ["-i", entrada]
    if a.marca:
        entradas += ["-i", a.marca]
        mx, my = a.marca_margem.split(":")
        m = "[1:v]" + (f"scale={a.marca_largura}:-1," if a.marca_largura else "") + "format=rgba[m]"
        grafo += f";{m};[base][m]overlay=W-w-{mx}:{my},format=yuv420p,{MARCAR}[v]"
    else:
        grafo += f";[base]{MARCAR}[v]"
    roda([*entradas, "-filter_complex", grafo, "-map", "[v]", "-map", "0:a?", "-af", af,
          "-c:v", "libx264", "-profile:v", "high", "-crf", str(crf), "-preset", "slow", "-pix_fmt", "yuv420p", *COR,
          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", saida])
    l, p = loudness(saida)
    print(f"  {pathlib.Path(saida).name}: {l} LUFS, pico {p} dBFS")


def sha(arq):
    h = hashlib.sha256()
    with open(arq, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("render")
    ap.add_argument("pasta")
    ap.add_argument("--nome", default="video")
    ap.add_argument("--sem-legenda")
    ap.add_argument("--vertical")
    ap.add_argument("--marca")
    ap.add_argument("--marca-margem", default="14:44")
    ap.add_argument("--marca-largura", type=int)
    ap.add_argument("--acelerar", type=float)
    ap.add_argument("--capa", type=float)
    a = ap.parse_args()
    if a.acelerar and not 0.5 <= a.acelerar <= 2:
        sys.exit("--acelerar entre 0.5 e 2 (até 1.05 é imperceptível).")
    os.makedirs(a.pasta, exist_ok=True)
    out = lambda s: os.path.join(a.pasta, f"{a.nome}-{s}")
    feitos = []

    print("→ mestre…")
    codificar(a.render, out("mestre.mp4"), 17, a)
    feitos.append(out("mestre.mp4"))
    open(out("mestre.mp4.sha256"), "w").write(f"{sha(out('mestre.mp4'))}  {a.nome}-mestre.mp4\n")
    if a.sem_legenda:
        print("→ sem legenda…")
        codificar(a.sem_legenda, out("sem-legenda.mp4"), 17, a)
        feitos.append(out("sem-legenda.mp4"))
    if a.vertical:
        print("→ vertical…")
        codificar(a.vertical, out("vertical-9x16.mp4"), 20, a)
        feitos.append(out("vertical-9x16.mp4"))

    print("→ versão leve…")
    v = next(s for s in sonda(out("mestre.mp4"))["streams"] if s["codec_type"] == "video")
    escala = "1280:-2" if int(v["width"]) >= int(v["height"]) else "-2:1280"
    roda(["-i", out("mestre.mp4"), "-vf", f"scale={escala}:flags=lanczos,format=yuv420p,{MARCAR}", "-c:v", "libx264", "-crf", "28", "-preset", "slow",
          *COR, "-c:a", "copy", "-movflags", "+faststart", out("leve.mp4")])
    print("→ capa…")
    t = a.capa if a.capa is not None else duracao(out("mestre.mp4")) * 0.4
    roda(["-ss", f"{t:.2f}", "-i", out("mestre.mp4"), "-frames:v", "1", out("capa.png")])

    print("\n→ conferência:")
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("verificar-entrega.py")), *feitos])
    print("Pronto em", a.pasta)


if __name__ == "__main__":
    main()
