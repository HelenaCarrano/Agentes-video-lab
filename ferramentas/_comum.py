"""Partes comuns das ferramentas: ffmpeg, cliente ElevenLabs, contador de créditos e registro em gastos.md.

Não é para rodar sozinho; os scripts de ferramentas/ importam daqui.
"""
import datetime, json, os, pathlib, re, shutil, subprocess, sys

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
# ffprobe: o que está ao lado do ffmpeg escolhido, senão o do PATH
_irmao = pathlib.Path(FF).with_name(pathlib.Path(FF).name.replace("ffmpeg", "ffprobe"))
FP = str(_irmao) if _irmao.exists() else (shutil.which("ffprobe") or "ffprobe")
SR = 48000
MARCA = re.compile(r"\[[^\]]*\]\s*")  # marcações de emoção do eleven_v4: [excited], [curious]...


def sem_marca(t):
    return MARCA.sub("", t)


def ff(*args, check=True):
    return subprocess.run([FF, "-hide_banner", "-nostdin", "-v", "error", "-y", *map(str, args)], check=check,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def ff_log(*args):
    """roda o ffmpeg e devolve o log (stderr) com o nível de informação: medidas de volume, pretos, parados"""
    return subprocess.run([FF, "-hide_banner", "-nostdin", *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stderr


def loudness(arq):
    """(LUFS integrado, pico dBFS) ou (None, None)"""
    t = ff_log("-i", arq, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-")
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", t)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def sonda(arq):
    """ffprobe em JSON: formato e streams"""
    r = subprocess.run([FP, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(arq)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"ffprobe não leu {arq}: {r.stderr[-400:]}")
    return json.loads(r.stdout)


def duracao(arq):
    return float(sonda(arq)["format"]["duration"])


def pcm(arq, sr=SR):
    """áudio mono float32 (precisa de numpy)"""
    import numpy as np
    r = subprocess.run([FF, "-v", "error", "-i", str(arq), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768


def grava_wav(x, dst, sr=SR):
    import numpy as np
    subprocess.run([FF, "-v", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", str(dst)],
                   input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes(), check=True)


def eleven(timeout=180):
    """cliente ElevenLabs com a chave de ELEVENLABS_API_KEY (ambiente ou .env da pasta atual ou de cima)"""
    try:
        from dotenv import find_dotenv, load_dotenv
        load_dotenv(find_dotenv(usecwd=True))
    except ImportError:
        pass
    if not os.environ.get("ELEVENLABS_API_KEY"):
        sys.exit("Falta ELEVENLABS_API_KEY (no ambiente ou num .env do projeto, que fica fora do git).")
    try:
        from elevenlabs import ElevenLabs
    except ImportError:
        sys.exit("Instale: pip install elevenlabs python-dotenv")
    return ElevenLabs(timeout=timeout)  # sem timeout, uma chamada presa trava tudo


def vozes(c):
    return {v.name: v.voice_id for v in c.voices.get_all().voices}


def creditos(c):
    """caracteres usados no mês (o contador às vezes demora a atualizar)"""
    try:
        s = c.user.subscription.get()
        return s.character_count, s.character_limit
    except Exception:
        return None, None


def registrar_gasto(gastos, oque, modelo, duracao_txt, creditos_txt, arquivo, aproveitada="aguardando quem aprova"):
    """acrescenta uma linha na tabela de gastos.md (se o arquivo existir)"""
    p = pathlib.Path(gastos)
    if not p.exists():
        print(f"(sem {p}: anote o gasto à mão)")
        return
    linha = f"| {datetime.date.today():%d/%m} | {oque} | {modelo} | {duracao_txt} | {creditos_txt} | `{arquivo}` | {aproveitada} |\n"
    txt = p.read_text(encoding="utf-8")
    # entra logo depois da última linha da tabela
    linhas = txt.splitlines(keepends=True)
    fim = max((i for i, l in enumerate(linhas) if l.startswith("|")), default=len(linhas) - 1)
    linhas.insert(fim + 1, linha)
    p.write_text("".join(linhas), encoding="utf-8")
    print(f"gasto registrado em {p}")


def pede_ok(gerar, custo_txt):
    """sem --gerar, mostra o custo e para: nada pago sai sem o ok de quem aprova"""
    print(custo_txt)
    if not gerar:
        sys.exit("Nada foi gerado. Mostre o custo a quem aprova e rode de novo com --gerar.")
