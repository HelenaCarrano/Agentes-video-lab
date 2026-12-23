<div align="center">

# 🎬 Agentes Video Lab

### Um gerador de vídeos de produto e de animações explicativas, feito por uma equipe de agentes.

**Cole o link de um vídeo de que você gostou. Os agentes fazem a engenharia reversa dele, leem o seu produto, escrevem o roteiro e montam o seu vídeo no mesmo estilo: com as telas do seu software ou como uma animação 3D narrada, sobre qualquer assunto.**

*A video generator for product videos and animated explainers, powered by a team of AI agents: reverse-engineer any reference video from a link, generate the script, and produce the final cut, from screen recordings or as a narrated 3D animation.*

![Remotion](https://img.shields.io/badge/Remotion-4.0-0b84f3?logo=remotion&logoColor=white)
![React](https://img.shields.io/badge/React-19-61dafb?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178c6?logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?logo=python&logoColor=white)
![ffmpeg](https://img.shields.io/badge/ffmpeg-full%20build-007808?logo=ffmpeg&logoColor=white)
![three.js](https://img.shields.io/badge/three.js-3D-000000?logo=threedotjs&logoColor=white)
![Claude Code](https://img.shields.io/badge/agents-Claude%20Code-d97757)

<img src="docs/img/banner.png" alt="Composição de exemplo do motor, em horizontal 16:9 e vertical 9:16" width="100%">

<sub>Renderizado pelo próprio motor (`motor/`): uma composição, dois formatos.</sub>

</div>

---

## ✨ Quatro ideias

| | |
|---|---|
| 🔎 **Engenharia reversa de referência** | Dê um **link** (YouTube, Vimeo, link direto) ou um arquivo. O kit baixa, mede ritmo, cortes, volume, paleta e fala, e um agente lê os quadros e escreve o **molde**: estrutura, gancho, virada para o produto, passagens, cartela e alvos numéricos. |
| ✍️ **Geração de roteiro** | O roteirista cruza o **molde** da referência com os **fatos** do seu software (lidos do código, da documentação e do site, cada um com fonte) e escreve três direções e o roteiro por batida, com a duração calculada pela voz. Um leitor cego testa se ele se entende sem contexto. |
| 🧸 **Gerador de animação** | Além do vídeo com as telas do produto, a equipe faz **animação 3D de storytelling** em código (mundo de brinquedo, personagem, câmera contínua), presa palavra por palavra a uma narração gerada. Serve para explicar qualquer assunto, e o único crédito gasto é o da voz. Também planeja personagem animado por IA. → [Animação](#-animação-3d-de-storytelling) |
| 🧑‍🤝‍🧑 **Uma equipe, cada um com a sua parte** | Dez agentes especializados, coordenados por um diretor. Cada um tem entrada, saída e regras próprias; só o diretor fala com você e só ele gasta crédito, **com o seu ok**. |

## 🧑‍🤝‍🧑 A equipe

| Agente | Responsabilidade | Entrega |
|---|---|---|
| 🎯 **diretor** *(agente principal)* | conversa com você, coordena a equipe, para nas decisões, registra estado, pedidos e gastos | `estado.md`, `pedidos.md`, `gastos.md` |
| 🔎 `analista-de-referencia` | engenharia reversa do vídeo de referência | `analise.md`, `molde.md` |
| 📚 `pesquisador-de-fatos` | a verdade sobre o seu software, com fonte | `fatos.md` |
| ✍️ `roteirista` | direções, roteiro e storyboard | `direcoes.md`, `roteiro.md` |
| 🙈 `leitor-cego` | lê o roteiro sem contexto e diz onde se perdeu | resposta curta |
| 🎨 `designer-de-motion` | cenas em Remotion com a sua marca | `motion/src/` |
| 🧸 `animador-3d` | animação 3D de storytelling em código, presa à voz | `motion/src/filme/` |
| ✒️ `animador-2d` | animação 2D em código, cara de gravura, sem créditos ([guia](guia/08-motor-2d.md)) | `cenas/` |
| 🤖 `diretor-de-ia` | planeja e revisa cenas geradas por IA | `ia/<id>/plano.md` |
| 🔊 `produtor-de-som` | voz, música, efeitos, volume (−14 LUFS) | plano de som, `licencas.md` |
| 🎞️ `montador` | montagem, versão vertical, exportação | prévias e entrega |
| ✅ `revisor-final` | revisa como quem nunca viu o vídeo | problemas graves e pequenos |

Detalhes e como criar um agente novo: [`guia/06-agentes.md`](guia/06-agentes.md) · definições em [`agentes/`](agentes/).

## 🗺️ Como funciona

```mermaid
flowchart TD
    L["🔗 Link ou arquivo<br/>de referência"] --> A["🔎 analista-de-referencia<br/>engenharia reversa → molde.md"]
    S["💻 Seu software ou assunto<br/>código · docs · site · fontes"] --> P["📚 pesquisador-de-fatos<br/>→ fatos.md"]
    A --> R
    P --> R["✍️ roteirista<br/>direções + roteiro"]
    R --> B["🙈 leitor-cego"]
    B --> R
    R --> D1{{"⏸ você decide<br/>direção · roteiro"}}
    D1 --> M["🎨 designer-de-motion"]
    D1 --> A3["🧸 animador-3d"]
    D1 --> I["🤖 diretor-de-ia"]
    D1 --> O["🔊 produtor-de-som"]
    M --> E{{"⏸ você aprova o estilo"}}
    M & A3 & I & O --> MO["🎞️ montador<br/>16:9 + 9:16"]
    MO --> RV["✅ revisor-final"]
    RV --> C{{"⏸ corte final<br/>aprova · ajusta · rejeita"}}
    C --> X["📦 mestre · leve 720p · vertical · capa · .srt"]
```

As caixas com ⏸ são **decisões suas**. O agente nunca aprova por você e nenhum crédito é gasto sem o seu ok.

## 🚀 Começando

### 1. Instale o que precisa

| Ferramenta | Para quê | Instalação |
|---|---|---|
| **Node 22+** | Remotion | [nodejs.org](https://nodejs.org) |
| **ffmpeg completo** | analisar, exportar e checar vídeo | Windows `winget install -e --id Gyan.FFmpeg` · Mac `brew install ffmpeg` · Linux `apt install ffmpeg` |
| **Python 3.10+** | as ferramentas | [python.org](https://python.org) |
| **Claude Code** | os agentes | [claude.com/claude-code](https://claude.com/claude-code) |
| `yt-dlp` | baixar a referência **por link** | `pip install yt-dlp` |
| *opcional* `faster-whisper` | transcrever vídeos sem legenda | `pip install faster-whisper` |
| *opcional* ElevenLabs | voz, efeitos e trilha pelas ferramentas | `pip install elevenlabs python-dotenv numpy` e `ELEVENLABS_API_KEY` num `.env` do projeto (fora do git) |
| *opcional* PyTorch e Transformers | teste cego dos sons (`ouvir-sons.py`), na sua máquina e sem créditos | `pip install numpy torch transformers` (os modelos, uns 1,8 GB, baixam sozinhos na primeira vez) |
| *opcional* gerador de IA | voz, música, imagem e vídeo | sempre com o **ok antes de gastar** |

> O ffmpeg que vem dentro do Remotion é reduzido e não serve. Se o seu não estiver no PATH: `export FFMPEG=/caminho/ffmpeg` (PowerShell: `$env:FFMPEG="C:\...\ffmpeg.exe"`).

### 2. Crie o projeto
```bash
git clone https://github.com/HelenaCarrano/Agentes-video-lab.git && cd Agentes-video-lab
python ferramentas/novo-video.py meu-video
cd projetos/meu-video/motion && npm install && cd ..
```
Isso cria `projetos/meu-video/` com os documentos do modelo, o motor Remotion, o `CLAUDE.md` do **diretor** e a equipe em `.claude/agents/`.

### 3. Peça o vídeo
```bash
claude        # dentro de projetos/meu-video
```
> Quero um vídeo de lançamento do meu software, que está em `~/codigo/meu-app` (site: https://meuapp.com), **no estilo deste vídeo: https://www.youtube.com/watch?v=…** . Duração: 45 s. Vai passar no LinkedIn.

Ou, para uma animação:
> Quero uma animação 3D de 1:30, estilo reel explicativo, ensinando como funciona a assinatura digital, **no estilo deste reel: https://www.instagram.com/reel/…** . Termina com a cartela da minha marca.

O diretor então:
1. chama o **analista-de-referencia**, que baixa o vídeo e devolve o molde;
2. chama o **pesquisador-de-fatos**, que lê o seu software e escreve `fatos.md`;
3. chama o **roteirista**, que propõe três direções e **para para você escolher**;
4. segue por roteiro, estilo, produção e revisão, parando onde o guia manda. Numa animação, ele gera primeiro a narração com o tempo de cada palavra (mostrando o custo antes) e chama o **animador-3d**.

### 4. Só a análise de uma referência (sem agentes)
```bash
python ferramentas/analisar-referencia.py https://www.youtube.com/watch?v=… --saida analise-ref
# ou com um arquivo local
python ferramentas/analisar-referencia.py ref.mp4 --saida analise-ref
```

| Saída | O que traz |
|---|---|
| `analise.md` | duração, formato, nº de cortes e cena média, volume (LUFS) e pico, quadros pretos e parados, paleta dominante, fala e ritmo (palavras/s) |
| `folha.png` | 30 quadros do vídeo em uma imagem |
| `abertura.png` · `fechamento.png` | os 3 primeiros e os 3 últimos segundos |
| `cortes.png` · `cortes.json` | o começo de cada cena e os tempos dos cortes |
| `fonte/` | (só com link) o vídeo baixado, as legendas do próprio vídeo e `fonte.md` com URL, título e data |

Com link, as **legendas do próprio vídeo** viram a transcrição, sem precisar do whisper. → [`guia/03-referencias.md`](guia/03-referencias.md)

> ⚖️ **A referência é um molde, não um molde de cópia.** Baixe só vídeos que você pode analisar e use a estrutura, o ritmo e as passagens. Nunca reaproveite marca, texto, música, imagem ou voz de terceiros.

### 5. Exporte e confira
```bash
python ferramentas/exportar.py out/filme.mp4 projetos/meu-video/entrega --nome meu-video \
       --sem-legenda out/filme-sem-legenda.mp4 --marca marca.png --acelerar 1.05
```
Sai o mestre, a versão sem legenda, a leve (para o celular) e a capa, todos em faixa de TV com a cor BT.709 marcada, −14 LUFS e a marca d'água; `--acelerar` até 1.05 encurta sem ninguém perceber. No fim ele roda a conferência sozinho:
```text
── entrega/meu-video-mestre.mp4
OK       duração 90.4 s
OK       quadro 1080x1920 (9:16)
OK       30.00 q/s
OK       H.264 yuv420p, faixa tv
OK       cor bt709/bt709/bt709
OK       áudio aac 48000 Hz
OK       volume -14.1 LUFS (alvo −14 ±1)
OK       pico -1.7 dBFS (limite −1)
OK       quadros pretos: 0
OK       trechos parados > 1 s: 0
OK       faststart (começa a tocar antes de baixar tudo)
Tudo certo.
```
> A conferência reconhece 16:9, 9:16, 4:5 e 1:1 e não dá alarme falso. Por isso **todo ATENÇÃO é para levar a sério**: um aviso ignorado já deixou passar vídeo com a cor errada (faixa cheia, que sai lavada em alguns apps).

## 🧸 Animação 3D de storytelling

<img src="docs/img/animacao.png" alt="Três quadros do exemplo de animação 3D: mundo de brinquedo, personagem, cadeado e etiqueta CRIPTOGRAFIA" width="100%">

<sub>`ExemploAnimacao`, renderizado pelo motor: mundo low-poly, câmera contínua, personagem com poses, etiqueta presa ao objeto e legenda de uma palavra.</sub>

O estilo dos reels 3D explicativos, **feito em código** (Remotion + three.js), sem gerador de vídeo: o único crédito é o da voz. A ideia central: **a voz vem primeiro e manda em tudo**. Cada movimento é preso a uma palavra da narração. Trocou uma frase, a animação se ajusta sozinha.

```bash
# 1. narração com o tempo de cada palavra (sem --gerar só mostra o custo)
python ferramentas/narracao-com-tempos.py roteiro-falas.txt --voz "Nome da voz" --saida som/narracao --gerar
# 2. o animador-3d monta o mundo em motion/src/filme/ com as peças de motor/src/animacao/
# 3. render (sempre com --gl=angle)
npx remotion render Filme out/filme.mp4 --gl=angle
```

```tsx
const T = criaTempos(TEMPOS);                       // tempos.json da narração
const M = { cadeado: T.palavra(2, "tranca") };      // marco = uma palavra, nunca um segundo solto
const camera = criaCamera(T, plano);                // um plano por cena, deslize de 1 s entre elas
<Boneco pose={linhaPose(s, PASSOS)} respira={Math.sin(s * 3) * 0.012} />
<Etiqueta texto="CRIPTOGRAFIA" ponto={POS_CADEADO} de={M.cadeado} ate={T.cena(2).fim} camera={camera} fov={56} />
```

| | |
|---|---|
| 🗣️ **Roteiro em laço** | "Mas [problema]… Então você [solução]… **Esse é o [nome]**." Cada termo vira uma etiqueta no objeto |
| 🎥 **Plano-sequência** | um mundo só; a câmera desliza entre cenas e passa por vários pontos numa grua, sem corte seco |
| 🧍 **Personagem de brinquedo** | ombros de verdade, mãos que alcançam objetos, poses-chave presas às viradas da história |
| 🔊 **Som em cada ação** | efeitos presos aos mesmos marcos, trilha baixa, −14 LUFS |
| ✂️ **Encurtar sem estragar** | corte frases inteiras (a cena fica com duração zero) e acelere no máximo 5% |

Também tem o caminho do **personagem animado por IA** (os 12 princípios da animação aplicados ao prompt). Tudo em [`guia/07-animacao.md`](guia/07-animacao.md) · agente [`agentes/animador-3d.md`](agentes/animador-3d.md).

## 📱 Versão vertical (9:16) de verdade

```tsx
<Camera origem={{ w: 1920, h: 1080 }} destino={{ w: 1080, h: 1920 }}
        keyframes={[[0, 960, 540, 1], [150, 960, 520, 0.88], [200, 960, 420, 0.88]]}>
  <FormatoVertical.Provider value={true}>
    <MinhaComposicao />
  </FormatoVertical.Provider>
</Camera>
```
A composição horizontal aprovada **não muda**; uma câmera a filma e vai para onde a ação está em cada cena. Cenas que não funcionam estreitas leem `useVertical()` e se reorganizam só nesse modo. Marca em cima, legendas grandes embaixo, áreas seguras de Reels/Shorts/Stories. Como a interface é desenhada em código, sai nítida mesmo ampliada. → [`guia/04-producao.md`](guia/04-producao.md)

## 🧰 O que tem dentro

```
.
├── agentes/         a equipe: um arquivo por agente (frontmatter do Claude Code)
├── guia/            fluxo, regras, referências, produção, equipe, animação, ffmpeg
├── modelo/          CLAUDE.md do diretor + documentos em branco do projeto
├── motor/           Remotion base: marca.json, tema, TextoCinetico, Cursor, Camera, Legendas, Fundos
│   └── src/animacao/   mundo 3D, boneco, câmera contínua, etiquetas, legenda de uma palavra
├── motor2d/         animação 2D em Python, sem créditos: personagem por ficha, cenário, luz, pano, cabelo e cachecol ao vento
├── ferramentas/     scripts em Python
└── projetos/        ← seus vídeos (fora do git)
```

<details>
<summary><b>🔧 Ferramentas</b></summary>

| Script | O que faz |
|---|---|
| ⚠️ **as que geram com custo** | amostras, narração e efeitos só mostram o custo; geram com `--gerar` (depois do ok) e registram o gasto em `gastos.md` |
| `novo-video.py <nome>` | cria `projetos/<nome>/` com modelo, motor, diretor e equipe |
| `analisar-referencia.py <link\|arquivo>` | baixa (se link), mede e fotografa a referência |
| `exportar.py <render> <pasta>` | mestre, sem legenda, vertical, leve e capa: faixa de TV + BT.709 completo, −14 LUFS, faststart; `--marca`, `--acelerar` |
| `verificar-entrega.py <video...>` | revisão técnica com OK/ATENÇÃO por item; reconhece o formato e reprova cor ou faixa erradas |
| `srt-para-json.py <srt> <json>` | legendas em quadros para o componente `Legendas` |
| `amostras-de-voz.py "<frase>" --vozes …` | a mesma frase em várias vozes + `comparar.mp3`, para escolher de ouvido; `--listar` mostra as vozes da conta |
| `narracao-com-tempos.py <roteiro>` | narração por cena com o tempo de cada palavra (`tempos.json`); `--cortar` remonta sem frases |
| `narracao-leitura-unica.py <roteiro>` | narração de uma vez só, cortada por cena no ponto mais silencioso (vídeo curto); `--a-partir N` refaz só o fim |
| `conferir-voz.py <audio>` | transcreve e compara com o roteiro: palavras faltando e fim cortado |
| `efeitos-e-trilha.py sons.json` | efeitos sonoros e trilha instrumental a partir de uma lista (`modelo/sons.json`) |
| `ouvir-sons.py tudo teste-de-sons.json` | confere cada som: teste cego (CLAP e AST, na sua máquina, sem créditos), volume por plano, som escondido, afinação e sincronismo |
| `envelope-voz.py` | energia da voz por quadro, para uma onda que reage à fala |
| `musica-compassos.py` | acha compassos "gêmeos" para emendar música sem pulo |

</details>

<details>
<summary><b>📏 As regras que não mudam</b></summary>

1. As paradas são de quem aprova; o agente nunca escolhe por ela/ele.
2. Nenhum crédito sem o ok: modelo, duração e custo antes de gerar; tudo vai para `gastos.md`.
3. A tela vem do produto real; a IA não desenha interface, logo ou número.
4. Só fatos com fonte; o que falta vira `[[CONFIRMAR]]`.
5. Nada de dado real na tela.
6. O agente confere por quadros, folhas e medidas, e diz o que não consegue avaliar (ritmo, música, voz).
7. Nada se sobrescreve; o refeito vai para `anteriores/`.
8. Duas tentativas e chama a pessoa. Poucas perguntas, cada uma com sugestão.
9. Voz de pessoa real só com autorização clara. Versão aprovada fica congelada.
10. Nunca `git push` pelo agente sem pedido explícito.

Lista completa em [`guia/02-regras.md`](guia/02-regras.md).

</details>

<details>
<summary><b>🎯 Números-alvo de partida</b></summary>

| Item | Alvo |
|---|---|
| Quadro | 1920×1080, 30 q/s |
| Duração | curto 20–35 s · médio 45–60 s · longo 60–95 s |
| Narração | ~2,0–2,4 palavras/s em português (meça a voz real) |
| Algo novo na tela | a cada 2–3 s |
| Texto na tela | 2–6 palavras por linha, uma destacada |
| Volume | −14 LUFS, pico ≤ −1 dBTP, música ~10 dB abaixo da voz |
| Cor | BT.709 marcado no arquivo |

A análise da sua referência diz onde ajustar.

</details>

## 🔐 O que não vai para o repositório

Tudo que é de um vídeo: `projetos/`, mídia (`.mp4`, `.wav`, `.mp3`, `.srt`), `node_modules`, renders (`out/`) e segredos (`.env`). Está no `.gitignore`. Só entram os agentes, o guia, o modelo, o motor e as ferramentas.

## 🤝 Contribuindo

Melhorou um agente, uma peça do motor ou uma ferramenta? Mantenha tudo **genérico**: cores vindas de `marca.json`, nenhum nome de empresa ou dado de cliente no código. Abra um PR descrevendo o que mudou e como testou.

## 📄 Licenças e avisos

- **Remotion** é gratuito para pessoas e times pequenos; empresas maiores precisam de licença. Confira em [remotion.dev/license](https://www.remotion.dev/license).
- Música, vozes, imagens e fontes têm licenças próprias: registre cada uma em `licencas.md` do projeto.
- Ao usar logos de outras marcas ou conteúdo gerado por IA, confira os termos da plataforma onde o vídeo vai ser publicado.
- Baixar vídeos de terceiros pode ter restrições nos termos de cada plataforma; use a referência apenas para análise.
