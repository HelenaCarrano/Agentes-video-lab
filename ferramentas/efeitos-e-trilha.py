#!/usr/bin/env python3
"""Efeitos sonoros e trilha instrumental gerados (ElevenLabs), a partir de uma lista em JSON.

Uso:
    python ferramentas/efeitos-e-trilha.py sons.json --saida som            # mostra o que falta e a estimativa
    python ferramentas/efeitos-e-trilha.py sons.json --saida som --gerar    # gera o que falta (gasta créditos)
        [--so efeitos | --so trilha]
Pula o que já existe: para refazer um efeito, apague só o arquivo dele (ou crie um id novo, ex. "pop-v2").

sons.json (modelo em modelo/sons.json):
    {
      "estilo": "playful 3D toy-world cartoon, clean, friendly, not scary",     ← entra no fim de todo efeito
      "efeitos": { "pop": {"prompt": "Short clean cartoon pop for a label appearing", "duracao": 0.5}, ... },
      "trilha":  { "prompt": "Instrumental ... no lead melody competing with speech. No vocals of any kind.",
                   "duracao": 95, "arquivo": "trilha-v1.mp3" }
    }

Saída: <saida>/efeitos/<id>.mp3 e <saida>/musica/<arquivo>. O instante de cada efeito fica no código da
animação, preso a uma palavra (Mickey Mousing: cada ação visível tem som). Registra o gasto em gastos.md e
mostra o contador de créditos da conta antes e depois. Confira a licença comercial do plano em licencas.md.

O que funcionou:
- efeito curto e descrito pelo material e pelo movimento ("metal padlock falling with a whistle then a thud");
- todos no mesmo estilo (a chave "estilo"); volume dos efeitos ~50% e trilha bem baixa na mixagem;
- trilha descrita por trechos com os segundos do roteiro ("0–13 s curioso; 35–50 s tenso; final resolvido aos 93 s"),
  sempre "no vocals of any kind" (textura de voz na música parece uma segunda locução).
"""
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _comum import creditos, eleven, pede_ok, registrar_gasto  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lista")
    ap.add_argument("--saida", default="som")
    ap.add_argument("--so", choices=["efeitos", "trilha"])
    ap.add_argument("--modelo-efeito", default="eleven_text_to_sound_v3")
    ap.add_argument("--modelo-musica", default="music_v2_5")
    ap.add_argument("--gastos", default="gastos.md")
    ap.add_argument("--gerar", action="store_true")
    a = ap.parse_args()

    cfg = json.loads(pathlib.Path(a.lista).read_text(encoding="utf-8"))
    estilo = cfg.get("estilo", "").strip()
    saida = pathlib.Path(a.saida)
    pe, pm = saida / "efeitos", saida / "musica"
    efeitos = {} if a.so == "trilha" else {k: v for k, v in cfg.get("efeitos", {}).items() if not (pe / f"{k}.mp3").exists()}
    trilha = None if a.so == "efeitos" else cfg.get("trilha")
    if trilha and (pm / trilha.get("arquivo", "trilha-v1.mp3")).exists():
        trilha = None
    if not efeitos and not trilha:
        print("Nada a gerar: tudo já existe.")
        return
    seg = sum(float(v.get("duracao", 1.5)) for v in efeitos.values())
    txt = f"{len(efeitos)} efeito(s), {seg:.1f} s no total ({a.modelo_efeito})"
    if trilha:
        txt += f" + trilha de {trilha['duracao']} s ({a.modelo_musica})"
    txt += ".\nO preço depende do plano (efeito por segundo, música por minuto): confira no painel da ElevenLabs e mostre a quem aprova."
    for k in efeitos:
        txt += f"\n  - {k}"
    pede_ok(a.gerar, txt)

    c = eleven()
    antes, _ = creditos(c)
    if efeitos:
        pe.mkdir(parents=True, exist_ok=True)
        for k, v in efeitos.items():
            prompt = v["prompt"] + (f". Style: {estilo}" if estilo else "")
            audio = c.text_to_sound_effects.convert(text=prompt, model_id=a.modelo_efeito, duration_seconds=float(v.get("duracao", 1.5)),
                                                    prompt_influence=float(v.get("influencia", 0.5)))
            (pe / f"{k}.mp3").write_bytes(b"".join(audio))  # junta antes de gravar: erro da API não deixa arquivo vazio
            print("ok", pe / f"{k}.mp3")
    if trilha:
        pm.mkdir(parents=True, exist_ok=True)
        dst = pm / trilha.get("arquivo", "trilha-v1.mp3")
        audio = c.music.compose(prompt=trilha["prompt"], music_length_ms=int(float(trilha["duracao"]) * 1000),
                                model_id=a.modelo_musica, force_instrumental=True)
        dst.write_bytes(b"".join(audio))
        print("ok", dst)
    depois, limite = creditos(c)
    gasto = f"{depois - antes} créditos" if antes is not None and depois is not None and depois > antes else "ver painel (contador não atualizou na hora)"
    print(f"gasto: {gasto}" + (f" · conta: {depois} de {limite}" if limite else ""))
    oque = " + ".join(x for x in [f"{len(efeitos)} efeitos sonoros" if efeitos else "", "trilha instrumental" if trilha else ""] if x)
    registrar_gasto(a.gastos, oque, " / ".join(m for m, u in [(a.modelo_efeito, efeitos), (a.modelo_musica, trilha)] if u),
                    f"{seg:.0f} s de efeitos" + (f" + {trilha['duracao']} s de trilha" if trilha else ""), gasto, saida)


if __name__ == "__main__":
    main()
