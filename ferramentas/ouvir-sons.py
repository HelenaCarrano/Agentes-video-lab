#!/usr/bin/env python3
"""Confere os sons de um vídeo: teste cego (cada som é reconhecido pelo que deveria ser?) e contas de mixagem.

Uso:
    python ferramentas/ouvir-sons.py conta    teste-de-sons.json --saida som/conferencia   # só contas, sem modelo
    python ferramentas/ouvir-sons.py cego     teste-de-sons.json --saida som/conferencia   # CLAP + AST
    python ferramentas/ouvir-sons.py tudo     teste-de-sons.json --saida som/conferencia
    python ferramentas/ouvir-sons.py calibrar pasta/ESC-50 [--por-classe 8]                 # o juiz acerta gravações reais?

Precisa de ffmpeg e numpy. O teste cego precisa também de:  pip install torch transformers
Os modelos são abertos, baixados uma vez do Hugging Face e rodados na sua máquina (com ou sem placa de vídeo).
Nenhum som é enviado para fora e não gasta crédito.

teste-de-sons.json (modelo em modelo/teste-de-sons.json; caminhos relativos ao próprio arquivo):
    {
      "video": "previa.mp4",                      ← opcional: para olhar os quadros em volta de cada batida
      "mistura": "previa.mp4",                    ← opcional: som final (áudio ou vídeo), para o volume por plano
      "cortes": [3.0, 7.5],                       ← segundos em que troca o plano
      "sons": {
        "gole": {"arquivo": "efeitos/gole.mp3",   ← o som sozinho, e quando ele toca
                 "instantes": [2.1], "ganho_db": -6,
                 "esperado": "someone swallowing a drink"},      ← em inglês; pode ser uma lista
        "vento": {"faixa": "faixas/vento.wav",    ← ou a faixa inteira, do tamanho do vídeo
                  "esperado": ["wind blowing"]},
        "acorde": {"faixa": "faixas/acorde.wav", "esperado": "...", "notas": ["D3", "A3"]}
      },
      "fundo": [{"arquivo": "musica.mp3", "ganho_db": -14}],     ← voz e trilha: contam para esconder, não são julgadas
      "pegadinhas": ["8-bit video game sound"]    ← opcional: somam-se às que já vêm aqui
    }

O que sai: relatorio.md, resultado.json e, com vídeo, sincronismo.png (olhe cada linha).

Os limites (leia antes de acreditar na nota):
- Quem escolhe ou ajusta um som pela nota do CLAP não pode usar a mesma nota como prova: ela sobe sozinha.
  Por isso o AST é a segunda opinião. Não ajuste nada por ele.
- Vale para um som sozinho. Com tudo misturado, o modelo erra muito mais.
- Reconhecer não é gostar: bonito, engraçado e natural é o ouvido de quem aprova que decide.
"""
import argparse, csv, json, os, pathlib, sys
import numpy as np
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # download comum: passa por redes com lista de sites liberados
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import FF, SR, ff_log, loudness, pcm, sonda  # noqa: E402

CLAP, AST = "laion/larger_clap_general", "MIT/ast-finetuned-audioset-10-10-0.4593"
# o que um som mal feito costuma parecer
PEGADINHAS = ["8-bit video game sound effect", "radio static noise", "door slamming", "white noise", "computer beep",
              "microphone being bumped", "electric buzz", "plastic bag crinkling", "vacuum cleaner", "spray can",
              "paper being torn", "laser gun sound effect", "car engine idling", "television noise", "frying food",
              "camera shutter click", "balloon popping", "synthesizer note", "glass breaking", "toilet flushing",
              "distorted audio glitch", "keyboard typing"]
# sons comuns: enchem a lista para o 1º lugar valer alguma coisa mesmo num vídeo com poucos sons
BANCO = ["rain falling", "thunder", "ocean waves", "a river flowing", "wind blowing", "fire crackling", "birds singing",
         "crickets chirping", "dog barking", "cat meowing", "horse galloping", "footsteps", "someone breathing",
         "a person sighing", "crowd talking", "applause", "laughter", "a bell ringing", "clock ticking", "knocking on a door",
         "water dripping", "airplane flying", "train passing", "helicopter", "drum hit", "a piano playing", "a violin playing",
         "explosion", "swoosh", "a deep rumble"]
BARK = [0, 100, 200, 300, 400, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150, 3700, 4400, 5300, 6400, 7700, 9500, 12000, 15500]
NOTAS = "C C# D D# E F F# G G# A A# B".split()
ADIANTADO, ATRASADO = 40, 60  # ms de folga entre som e imagem: som adiantado incomoda antes


# ── leitura ───────────────────────────────────────────────────────────────────────────────
def lista(x):
    return [x] if isinstance(x, str) else list(x)


def le(cfg_arq):
    """devolve (cfg, faixas {nome: onda do tamanho do vídeo}, soltos {nome: o som sozinho}, fundo)"""
    base = pathlib.Path(cfg_arq).resolve().parent
    cfg = json.loads(pathlib.Path(cfg_arq).read_text(encoding="utf-8"))
    ganho = lambda d: 10 ** (float(d.get("ganho_db", 0)) / 20)  # noqa: E731
    faixas, soltos = {}, {}
    for k in ("video", "mistura"):
        if cfg.get(k):
            cfg[k] = str(base / cfg[k])
    for nome, s in cfg["sons"].items():
        if "esperado" not in s:
            sys.exit(f"{nome}: falta 'esperado' (a descrição em inglês do que ele deveria ser)")
        if s.get("faixa"):
            faixas[nome] = pcm(base / s["faixa"]) * ganho(s)
            soltos[nome] = trecho_forte(faixas[nome])
        else:
            x = pcm(base / s["arquivo"])
            soltos[nome] = trecho_forte(x)
            if not s.get("instantes"):
                print(f"({nome}: sem 'instantes', fica fora das contas de mixagem)")
                continue
            f = np.zeros(int((max(s["instantes"]) + 1) * SR) + len(x), np.float32)
            for t in s["instantes"]:
                a = int(t * SR)
                f[a:a + len(x)] += x * ganho(s)
            faixas[nome] = f
    fundo = [pcm(base / d["arquivo"]) * ganho(d) for d in cfg.get("fundo", [])]
    n = max([len(x) for x in [*faixas.values(), *fundo]], default=0)
    junta = lambda x: np.pad(x, (0, n - len(x)))  # noqa: E731
    return cfg, {k: junta(x) for k, x in faixas.items()}, soltos, sum(map(junta, fundo), np.zeros(n, np.float32))


def trecho_forte(x, seg=10):
    """tira o silêncio das pontas e, se for longo, fica com os 10 s mais fortes (o que cabe no modelo)"""
    if not len(x) or not np.abs(x).max():
        return x
    v = np.flatnonzero(np.abs(x) > np.abs(x).max() * .01)
    x = x[max(0, v[0] - SR // 100):v[-1] + SR // 20]
    n = seg * SR
    if len(x) > n:
        e = np.concatenate([[0.], np.cumsum(x.astype(np.float64) ** 2)])
        a = int(np.argmax(e[n:] - e[:-n]))
        x = x[a:a + n]
    return x * (.7 / np.abs(x).max())  # mesmo volume para todos: volume não pode dar pista


# ── contas, sem modelo ────────────────────────────────────────────────────────────────────
def bandas(x, n=2048, passo=1024):
    """energia por quadro nas 24 faixas de Bark (como o ouvido separa grave de agudo)"""
    x = np.pad(x, (0, max(0, n - len(x))))
    q = np.lib.stride_tricks.sliding_window_view(x, n)[::passo]
    f = np.fft.rfftfreq(n, 1 / SR)
    lados = [(f >= a) & (f < b) for a, b in zip(BARK, BARK[1:])]
    P = np.concatenate([np.abs(np.fft.rfft(b * np.hanning(n))) ** 2 for b in np.array_split(q, max(1, len(q) // 500))])
    return np.stack([P[:, k].sum(1) for k in lados], 1) + 1e-9


def escondido(faixas, fundo):
    """cada som contra a soma de todo o resto, faixa a faixa, só enquanto ele está tocando.
    Vale a melhor faixa entre as que importam para o som (até 20 dB abaixo da mais forte dele)."""
    B = {k: bandas(x) for k, x in faixas.items()}
    total = sum(faixas.values()) + fundo
    r = {}
    for k, S in B.items():
        O = bandas(total - faixas[k])
        e = S.sum(1)
        toca = e > e.max() * 10 ** -2.5
        S, O = S[toca], O[toca]
        snr = 10 * np.log10(S / O)
        conta = S > S.max(1, keepdims=True) * .01
        melhor = np.where(conta, snr, -99).max(1)
        # no alto-falante do celular quase nada abaixo de 200 Hz sai
        fone = np.where(conta & (np.arange(24) >= 2), snr, -99).max(1)
        r[k] = dict(folga_db=float(np.median(melhor)), escondido=float((melhor < -6).mean()), escondido_celular=float((fone < -6).mean()),
                    acima_200hz=float(S[:, 2:].sum() / S.sum()))
    return r


def ataque(x, t, raio=.15):
    """instante real em que o som começa perto de t (maior subida de energia), em segundos; None se não houver"""
    h = SR // 200
    a = max(0, int((t - raio) * SR))
    y = x[a:int((t + raio) * SR)]
    if len(y) < 8 * h:
        return None
    e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12)
    if e.max() < 1e-4:
        return None
    pico = int(np.argmax(np.diff(e))) + 1
    ini = pico
    while ini > 0 and e[ini - 1] > e[pico] * .15 and e[ini - 1] < e[ini]:
        ini -= 1
    return a / SR + ini * h / SR


def nome_nota(f):
    m = 69 + 12 * np.log2(f / 440)
    k = int(round(m))
    return f"{NOTAS[k % 12]}{k // 12 - 1}", 100 * (m - k)


def freq_nota(n):
    return 440 * 2 ** ((NOTAS.index(n[:-1]) + 12 * (int(n[-1]) + 1) - 69) / 12)


def afinacao(x, notas, instantes):
    """para cada nota pedida, o pico mais perto e o desvio em centésimos de semitom. Nota repetida é medida em cada toque."""
    t = list(instantes or [0]) + [len(x) / SR]
    r = []
    for a, b in zip(t, t[1:]):
        y = x[int(a * SR):int(b * SR)]
        v = np.flatnonzero(np.abs(y) > np.abs(y).max() * .1) if len(y) else []
        if len(v) < SR // 10:
            continue
        y = y[v[0]:v[-1]]
        n = 1 << int(np.ceil(np.log2(len(y) * 4)))
        P = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
        for nota in notas:
            f0 = freq_nota(nota)
            i, j = int(f0 * 2 ** (-.8 / 12) * n / SR), int(f0 * 2 ** (.8 / 12) * n / SR) + 2
            k = i + int(np.argmax(P[i:j]))
            p, q, s = np.log(P[k - 1:k + 2] + 1e-12)
            f = (k + .5 * (p - s) / (p - 2 * q + s + 1e-12)) * SR / n
            r.append(dict(instante=round(float(a), 2), nota=nota, hz=round(float(f), 2), cents=round(float(1200 * np.log2(f / f0)), 1),
                          fraca=bool(P[k] < P.max() * .01)))
    return r


def volume_por_plano(mistura, cortes):
    d = float(sonda(mistura)["format"]["duration"])
    p = [0., *sorted(cortes), d]
    import re
    r = []
    for a, b in zip(p, p[1:]):
        t = ff_log("-ss", a, "-t", b - a, "-i", mistura, "-af", "ebur128", "-vn", "-f", "null", "-")
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", t)
        r.append(dict(de=round(a, 2), ate=round(b, 2), lufs=float(m[-1]) if m and float(m[-1]) > -69 else None))
    return r


def folha_sinc(video, batidas, dst, viz=2, maximo=40):
    """uma linha por batida: os quadros de -viz a +viz em volta do instante; o do meio é o da batida"""
    import subprocess
    s = next(s for s in sonda(video)["streams"] if s["codec_type"] == "video")
    a, b = s["r_frame_rate"].split("/")
    fps = float(a) / float(b)
    if len(batidas) > maximo:
        print(f"(sincronismo: {len(batidas)} batidas; a folha mostra {maximo}, espalhadas)")
        batidas = [batidas[i] for i in np.linspace(0, len(batidas) - 1, maximo).astype(int)]
    w = 180
    h = int(round(s["height"] * w / s["width"] / 2) * 2)
    linhas, ordem = [], []
    for nome, t in batidas:
        q = max(0, int(t * fps) - viz)
        r = subprocess.run([FF, "-v", "error", "-ss", str(max(0, (q - .4) / fps)), "-i", video, "-frames:v", str(2 * viz + 1), "-vf", f"scale={w}:{h}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        n = len(r) // (w * h * 3)
        if not n:
            continue
        im = np.frombuffer(r[:n * w * h * 3], np.uint8).reshape(n, h, w, 3).copy()
        im = np.concatenate([im, np.full((2 * viz + 1 - n, h, w, 3), 255, np.uint8)])
        k = min(viz, int(t * fps) - q)
        im[k, :4], im[k, -4:], im[k, :, :4], im[k, :, -4:] = ((220, 40, 40),) * 4
        linhas.append(np.hstack(im))
        ordem.append(f"{nome} {t:.2f}s")
    if not linhas:
        return []
    col = 2 if len(linhas) > 8 else 1
    while len(linhas) % col:
        linhas.append(np.full_like(linhas[0], 255))
    F = np.vstack([np.hstack([np.hstack([x, np.full((h, 20, 3), 255, np.uint8)]) for x in linhas[i:i + col]]) for i in range(0, len(linhas), col)])
    subprocess.run([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.shape[1]}x{F.shape[0]}", "-i", "-", "-frames:v", "1", str(dst)],
                   input=F.tobytes(), check=True)
    return ordem


def conta(cfg, faixas, fundo, saida):
    r = {}
    L = ["## Contas", ""]
    if cfg.get("mistura"):
        lu, pico = loudness(cfg["mistura"])
        r["volume"] = dict(lufs=lu, pico=pico, planos=volume_por_plano(cfg["mistura"], cfg.get("cortes", [])))
        L += [f"**Volume:** {lu} LUFS no total, pico {pico} dBFS." + (" **A MISTURA ESTÁ MUDA.**" if lu is None or lu < -60 else ""), ""]
        if cfg.get("cortes"):
            L += ["| Plano | LUFS | Em relação ao total |", "|---|---|---|"]
            for p in r["volume"]["planos"]:
                L.append(f"| {p['de']}–{p['ate']} s | {p['lufs'] if p['lufs'] is not None else 'silêncio ou curto demais'} | "
                         + (f"{p['lufs'] - lu:+.1f}" if p["lufs"] is not None and lu is not None else "") + " |")
            L.append("")
    if faixas:
        r["escondido"] = escondido(faixas, fundo)
        L += ["**Som escondido** (cada um contra todo o resto, em 24 faixas do grave ao agudo):", "",
              "| Som | Folga na melhor faixa | Tempo escondido | No celular | Energia acima de 200 Hz | |", "|---|---|---|---|---|---|"]
        for k, v in r["escondido"].items():
            av = "**escondido**" if v["escondido"] > .5 else "**some no celular**" if v["escondido_celular"] > .5 or v["acima_200hz"] < .05 else ""
            L.append(f"| {k} | {v['folga_db']:+.0f} dB | {v['escondido']:.0%} | {v['escondido_celular']:.0%} | {v['acima_200hz']:.0%} | {av} |")
        L.append("")
    af = {k: afinacao(faixas[k], s["notas"], s.get("instantes")) for k, s in cfg["sons"].items() if s.get("notas") and k in faixas}
    if af:
        r["afinacao"] = af
        L += ["**Afinação** (100 = um semitom; até uns 10 ninguém ouve):", "", "| Som | Instante | Nota | Medido | Desvio |", "|---|---|---|---|---|"]
        L += [f"| {k} | {n['instante']} s | {n['nota']} | {n['hz']} Hz | {n['cents']:+.0f}{' (nota muito fraca)' if n['fraca'] else ''}{' **desafinada**' if abs(n['cents']) > 15 else ''} |"
              for k, v in af.items() for n in v] + [""]
    bat = [(k, t) for k, s in cfg["sons"].items() if k in faixas and not s.get("continuo") for t in s.get("instantes", [])]
    if bat:
        r["sincronismo"] = []
        for k, t in bat:
            q = ataque(faixas[k], t)
            r["sincronismo"].append(dict(som=k, instante=round(t, 3), ms=None if q is None else round((q - t) * 1000)))
        med = [b for b in r["sincronismo"] if b["ms"] is not None]
        fora = [b for b in med if not -ADIANTADO <= b["ms"] <= ATRASADO]
        L += [f"**Sincronismo:** {len(bat)} batidas, {len(med)} com ataque medido, {len(fora)} fora da folga (−{ADIANTADO} a +{ATRASADO} ms)."]
        L += [f"- {b['som']} em {b['instante']} s: {b['ms']:+d} ms" for b in fora]
        L += ["", "Isto compara o som com o instante marcado. Se o instante marcado bate com a imagem, só olhando os quadros."]
        if cfg.get("video"):
            o = folha_sinc(cfg["video"], sorted(bat, key=lambda b: b[1]), saida / "sincronismo.png")
            if o:
                L += ["", "Quadros em volta de cada batida (`sincronismo.png`, borda vermelha = quadro da batida), na ordem de leitura: " + " · ".join(o) + "."]
        L.append("")
    return r, L


# ── teste cego ────────────────────────────────────────────────────────────────────────────
class Clap:
    def __init__(s):
        try:
            import torch
            from transformers import ClapModel, ClapProcessor
        except ImportError:
            sys.exit("O teste cego precisa de: pip install torch transformers")
        s.t = torch
        s.dev = "cuda" if torch.cuda.is_available() else "cpu"
        s.p, s.m = ClapProcessor.from_pretrained(CLAP), ClapModel.from_pretrained(CLAP).eval().to(s.dev)

    def _v(s, r):
        r = getattr(r, "pooler_output", r)  # versões novas do transformers devolvem um objeto
        return (r / r.norm(dim=-1, keepdim=True)).cpu().numpy()

    def textos(s, L):
        with s.t.no_grad():
            return s._v(s.m.get_text_features(**s.p.tokenizer(list(L), padding=True, return_tensors="pt").to(s.dev)))

    def sons(s, L, lote=8):
        r = []
        for i in range(0, len(L), lote):
            e = s.p.feature_extractor([np.asarray(x[:10 * SR]) for x in L[i:i + lote]], sampling_rate=SR, return_tensors="pt").to(s.dev)
            with s.t.no_grad():
                r.append(s._v(s.m.get_audio_features(**e)))
        return np.concatenate(r)


class Ast:
    def __init__(s):
        import torch
        from transformers import ASTFeatureExtractor, ASTForAudioClassification
        s.t, s.p, s.m = torch, ASTFeatureExtractor.from_pretrained(AST), ASTForAudioClassification.from_pretrained(AST).eval()
        s.rot = [s.m.config.id2label[i] for i in range(s.m.config.num_labels)]

    def __call__(s, x, n=5):
        import subprocess
        y = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "16000", "-f", "f32le", "-"],
                           input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        with s.t.no_grad():
            p = s.m(**s.p(np.frombuffer(y, np.float32), sampling_rate=16000, return_tensors="pt")).logits[0].sigmoid().numpy()
        return [(s.rot[i], float(p[i])) for i in np.argsort(-p)[:n]]


def cego(cfg, soltos):
    esp = {k: lista(s["esperado"]) for k, s in cfg["sons"].items()}
    todas = list(dict.fromkeys([e for v in esp.values() for e in v] + BANCO + PEGADINHAS + cfg.get("pegadinhas", [])))
    c = Clap()
    M = c.sons([soltos[k] for k in soltos]) @ c.textos(todas).T
    ast = Ast()
    r = {}
    L = ["## Teste cego", "", f"Cada som, sozinho e sem nome, contra {len(todas)} descrições (o que os sons deveriam ser, sons comuns e pegadinhas).", "",
         "| Som | Deveria ser | Lugar | O CLAP ouviu | O AST ouviu | |", "|---|---|---|---|---|---|"]
    for k, m in zip(soltos, M):
        o = np.argsort(-m)
        lugar = min(int(np.flatnonzero(o == todas.index(e))[0]) + 1 for e in esp[k])
        a = ast(soltos[k])
        v = "reconheceu" if lugar == 1 else "parecido" if lugar <= 5 else "**soa como outra coisa**"
        r[k] = dict(lugar=lugar, de=len(todas), clap=[(todas[i], round(float(m[i]), 3)) for i in o[:5]], ast=[(n, round(p, 3)) for n, p in a], veredito=v.strip("*"))
        L.append(f"| {k} | {esp[k][0]} | {lugar}º | " + "; ".join(todas[i] for i in o[:3]) + " | " + "; ".join(f"{n} {p:.0%}" for n, p in a[:3]) + f" | {v} |")
    L += ["", "- O CLAP é o principal e o AST é a segunda opinião, com rótulos prontos. Quando discordam, ouça.",
          "- Se o som foi escolhido ou ajustado pelo CLAP, o lugar acima vale pouco: olhe a coluna do AST.",
          "- Nada aqui diz se o som é bonito, natural ou engraçado.", ""]
    return r, L


def calibrar(pasta, por_classe):
    """ESC-50: 2.000 gravações reais de 50 tipos (git clone https://github.com/karolpiczak/ESC-50; uso não comercial, só para testar o juiz)"""
    P = pathlib.Path(pasta)
    linhas = list(csv.DictReader(open(P / "meta" / "esc50.csv", encoding="utf-8")))
    cl = sorted({x["category"] for x in linhas})
    if por_classe:
        linhas = [x for c in cl for x in [y for y in linhas if y["category"] == c][:por_classe]]
    c = Clap()
    T = c.textos([f"the sound of {x.replace('_', ' ')}" for x in cl])
    M, y = [], np.array([cl.index(x["category"]) for x in linhas])
    for i in range(0, len(linhas), 40):
        M.append(c.sons([trecho_forte(pcm(P / "audio" / x["filename"])) for x in linhas[i:i + 40]]) @ T.T)
        print(f"{min(i + 40, len(linhas))}/{len(linhas)}", flush=True)
    M = np.concatenate(M)
    o = np.argsort(-M, 1)
    print(f"\n{len(y)} gravações reais, {len(cl)} tipos, sem mostrar os nomes ao modelo")
    print(f"acertou de primeira: {(o[:, 0] == y).mean():.0%}   entre os 5 primeiros: {(o[:, :5] == y[:, None]).any(1).mean():.0%}")
    ac = {k: (o[y == i, 0] == i).mean() for i, k in enumerate(cl)}
    print("em que NÃO confiar (acerta menos de 60%):")
    for k in sorted(ac, key=ac.get):
        if ac[k] < .6:
            e = o[y == cl.index(k), 0]
            e = e[e != cl.index(k)]
            print(f"  {k}: {ac[k]:.0%}, confunde com {cl[np.bincount(e).argmax()]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["conta", "cego", "tudo", "calibrar"])
    ap.add_argument("alvo", help="teste-de-sons.json, ou a pasta do ESC-50 no calibrar")
    ap.add_argument("--saida", default="som/conferencia")
    ap.add_argument("--por-classe", type=int, default=0, help="calibrar: quantas gravações de cada tipo (0 = todas)")
    a = ap.parse_args()
    if a.comando == "calibrar":
        return calibrar(a.alvo, a.por_classe)
    cfg, faixas, soltos, fundo = le(a.alvo)
    saida = pathlib.Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    r, L = {}, ["# Conferência dos sons", ""]
    if a.comando in ("cego", "tudo"):
        r["cego"], l = cego(cfg, soltos)
        L += l
    if a.comando in ("conta", "tudo"):
        q, l = conta(cfg, faixas, fundo, saida)
        r.update(q)
        L += l
    (saida / "resultado.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    (saida / "relatorio.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    print(f"→ {saida / 'relatorio.md'}")


if __name__ == "__main__":
    main()
