# Animação: storytelling 3D em código (e personagem com IA)

Dois caminhos principais para um vídeo animado, e um terceiro (seção C) para visual de pintura sem créditos. Escolha na direção (parada 1):

| | **A. 3D em código** (Remotion + three.js) | **B. Personagem com IA** (gerador de vídeo) |
|---|---|---|
| Para quê | explicar uma ideia técnica num mundo de brinquedo, estilo reel 3D explicativo | um personagem expressivo numa história curta |
| Custo | só a voz e os efeitos (nenhum crédito de vídeo) | cada clipe custa; refazer custa de novo |
| Controle | total: cada movimento preso a uma palavra; trocou a fala, a animação se ajusta | o meio do movimento é da IA; o resto se ajusta na montagem |
| Duração boa | 60–95 s | 25–45 s |
| Peças | `motor/src/animacao/` + `ferramentas/narracao-com-tempos.py` | `agentes/diretor-de-ia.md` + a seção B abaixo |

O agente do caminho A é o **`animador-3d`** (`agentes/animador-3d.md`).

---

## O que prende (estrutura do roteiro)

Molde que funcionou, tirado de reels 3D explicativos (analise o seu com `analisar-referencia.py`):

1. **Gancho com o erro**, nos primeiros 2 s: mostra o desastre ("se você fizer assim, qualquer um lê").
2. **O laço que se repete:** "Mas [problema]… Então você [solução]… **Esse é o [nome técnico].**" Cada volta tem de 8 a 15 s e ensina um termo.
3. Cada termo vira uma **etiqueta** (pílula) presa ao objeto na tela, e a palavra fica destacada na legenda.
4. Segunda pessoa ("você"), frases curtas, uma ideia por frase.
5. **Respiro com humor** perto do fim (opcional).
6. **Fechamento:** conquista ("pronto, você fez") ou pergunta para a marca ("a sua empresa está segura?"), e depois a cartela.
7. Chamada de comentário ("comenta X") só em vídeo orgânico. Num anúncio, deixe só o botão.

Um bloco do roteiro corresponde a uma cena e a um trecho de narração. Escreva os blocos em `roteiro-falas.txt`, separados por uma linha em branco. O `roteirista` já escreve nesse formato quando a direção é animação.

---

## A. 3D em código

### A ordem (a voz vem primeiro)

| # | Passo | Quem faz | Sai |
|---|---|---|---|
| 1 | Roteiro aprovado, um bloco por cena | roteirista | `roteiro-falas.txt` |
| 2 | Amostras: a mesma frase em 3 ou 4 vozes | `amostras-de-voz.py` (custo pequeno, com ok) | `comparar.mp3`; quem aprova escolhe |
| 3 | Narração com o tempo de cada palavra | `narracao-com-tempos.py` ou `narracao-leitura-unica.py` (com ok) | `narracao.wav`, `tempos.json` |
| 3b | Conferir a voz (texto inteiro, fim não cortado) | `conferir-voz.py` | OK ou a lista do que refazer |
| 4 | Mundo, personagem e objetos | animador-3d | `motion/src/filme/` |
| 5 | **Marcos**: cada acontecimento ganha nome e é uma palavra | animador-3d | `const M = { ... }` |
| 6 | Câmera: um plano por cena e grua nas cenas longas | animador-3d | `criaCamera`, `criaGrua` |
| 7 | Etiquetas, legenda de uma palavra e cartela | animador-3d | `Etiqueta`, `LegendaPalavra`, `Sobe` |
| 8 | Prévia sem som, revisão de quem aprova (**parada**) | montador | `previa-v1.mp4` |
| 9 | Efeitos em cada ação e trilha, presos aos marcos | `efeitos-e-trilha.py` + produtor-de-som | `Sons`, `licencas.md` |
| 10 | Versões com e sem legenda, marca d'água, −14 LUFS | `exportar.py` (montador) | entrega conferida |

```bash
python ferramentas/amostras-de-voz.py "A frase do gancho." --vozes "Voz A" "Voz B" "Voz C"    # custo; depois --gerar
python ferramentas/narracao-com-tempos.py roteiro-falas.txt --voz "Nome" --saida som/narracao   # só mostra o custo
python ferramentas/narracao-com-tempos.py roteiro-falas.txt --voz "Nome" --saida som/narracao --gerar   # depois do ok
python ferramentas/conferir-voz.py som/narracao/narracao.wav --roteiro roteiro-falas.txt
cp som/narracao/tempos.json motion/src/filme/  &&  cp som/narracao/narracao.wav motion/public/
npx remotion render Filme out/filme.mp4 --gl=angle --color-space=bt709
npx remotion render FilmeSemLegenda out/filme-sem-legenda.mp4 --gl=angle --color-space=bt709
python ferramentas/exportar.py out/filme.mp4 entrega --nome meu-video --sem-legenda out/filme-sem-legenda.mp4 --marca marca.png
```

### As peças (`motor/src/animacao/`)

| Peça | O que faz |
|---|---|
| `tempos.ts` | `criaTempos(json)` → `cena(n)`, `palavra(n, "chave")`, `cenaAtual(s)`, `duracao`; `prog`, `arco`, curvas `suave` e `sai` |
| `mundo.tsx` | `Mat` (fosco, facetado), `Predio`, `Arvore`, `Cidade`, `Luzes` (céu, névoa, sombra), `useTextura` (letreiro em canvas) |
| `boneco.tsx` | `Boneco` com ombros e mãos que alcançam alvos, `POSES`, `mistura`, `linhaPose` (poses presas a palavras) |
| `camera3d.tsx` | `Plano`, `criaCamera` (deslize de 1 s entre cenas, pula cenas cortadas), `criaGrua` (curva Catmull-Rom sem parar), `CameraDirigida`, `projeta` |
| `sobreposicoes.tsx` | `Etiqueta` (pílula presa a um ponto 3D, que segue o objeto), `LegendaPalavra`, `Sobe` (entrada da cartela) |
| `ExemploAnimacao.tsx` | tudo junto em 15 s: `npm run render:animacao` |

As cores do mundo ficam em `marca.json` → `mundo`. A marca entra no destaque, nas etiquetas e na cartela.

### Regras do estilo

**Mundo**
- Low-poly de brinquedo: caixas, esferas e cilindros, `flatShading`, cores chapadas e claras, sem metal, céu claro com névoa no fundo e uma luz de dia com sombra suave.
- Um mundo só, onde as cenas acontecem em lugares diferentes. A câmera passeia entre eles, num plano-sequência, sem corte seco.
- Para mostrar o que tem dentro (prédio, máquina, cofre), use uma **vista em corte**: a fachada sai e volta.
- Use `random("semente")` do Remotion, nunca `Math.random()`, que muda a cada quadro e faz tudo piscar.

**Movimento**
- **Tudo preso à fala:** nenhum número de segundo solto no código, só `palavra(n, "x") ± ajuste`. Trocou a narração, a animação acompanha.
- Objetos voam em **arco** (`arco`), entram com antecipação e assentam com `sai`.
- Nada aparece do nada: o objeto sai de dentro de algo (o documento sai do cofre, a cópia sai da mão).
- Nada atravessa nada. Confira os stills em volta de cada marco: braço no corpo, objeto na parede, etiqueta em cima de etiqueta.
- O personagem nunca fica parado: `respira`, olha para o que acontece e muda de pose em cada virada da história (`linhaPose`). Ele é simpático: o vilão é a ideia, não a pessoa.
- A câmera também não para: o deslize entre cenas, a grua, um balanço leve (`sin`) e uma tremida curta só nos impactos.
- Algo novo na tela a cada 2–3 s. Se o `verificar-entrega.py` acusar trecho parado de mais de 1 s, dê movimento a ele.

**Tela (9:16)**
- Uma ideia por plano. A ação fica no terço do meio.
- A legenda de uma palavra fica na faixa de baixo (y ≈ 1330 de 1920) e as etiquetas entre y 260 e 1180. Nada pode ficar embaixo da interface do app.
- Todo texto é feito em código, nunca pela IA, numa fonte da marca. Etiqueta em CAIXA ALTA com espaçamento, de 1 a 4 palavras.
- Escrevendo a fala com outra grafia só para a voz pronunciar certo (um acento forçado)? Corrija essa palavra na legenda (`mostra`).
- A cartela final é a cena desfocada atrás de um véu na cor da marca, com logo, pergunta, frase curta, botão e itens entrando um após o outro (`Sobe`). Ela dura de 3 a 6 s.

**Render**
- `--gl=angle` em todo render e still 3D (foi o que funcionou no Windows) e `--color-space=bt709` no render final.
- Entregue sempre pelo `exportar.py`: o render do Remotion sai em faixa cheia (`yuvj420p`) e só a exportação deixa a cor certa para as redes.
- Para conferir, use stills com `--scale=0.33` em volta de cada marco, numa folha só (`guia/comandos-ffmpeg.md`).
- As composições `Filme` e `FilmeSemLegenda` são a mesma, com a prop `semLegenda`.

### Voz (o que aprendemos)
- Uma **voz de catálogo** (ElevenLabs `eleven_v4`) foi melhor do que clonar a voz de um áudio curto, que saiu fina e sem entonação. Voz de pessoa real só com autorização clara.
- **Um bloco por cena, com o texto vizinho como contexto**, deu uma narração corrida em 1:30. Já frases geradas uma a uma soam como "frases soltas" e o tom muda entre elas.
- Em vídeo curto (~30 s), faça **uma leitura única** e corte nas palavras, no ponto mais silencioso entre as cenas (`narracao-leitura-unica.py`; `--minimo 5=12` dá mais tempo de tela a uma cena, com o silêncio no fim dela).
- Marcações de emoção do v4 (`[excited]`, `[curious]`, `[dramatic]`) mudam a entonação e não são faladas.
- O parâmetro `speed` do v4 quase não muda nada. Esticar com rubberband para desacelerar engole palavras curtas: não faça.
- A ElevenLabs às vezes **corta o fim do áudio**. Confira a última palavra com a transcrição e corte até o fim do arquivo, nunca no fim da última palavra do alinhamento.
- Uma pausa inventada no meio da frase soa falsa. Entre frases, use o respiro de 0,35 s. Se a imagem precisa de mais tempo de tela, o tempo extra vai **no fim da frase**.
- A transcrição (Scribe) confere se o texto saiu inteiro, mas ela erra nome de marca mesmo quando a pronúncia está certa. O ouvido de quem aprova decide.
- Mix da voz sem compressor, só ganho (pico 0,95). Se a música ou os efeitos cobrem a fala, abaixe eles (~×0,6).
- **Trocou uma frase?** Refaça só o bloco dela, que sai barato. Na leitura única, refaça a partir da frase até o fim, para a entonação continuar igual.

### Som
- Um efeito para cada ação visível (Mickey Mousing), no mesmo estilo de brinquedo: limpo, nada assustador. Cada efeito tem um id e entra no instante do marco.
- Os efeitos ficam em ~50% e a trilha instrumental bem baixa (~0,06 de volume). A trilha sobe um pouco na cartela e some em 1,5 s.
- Efeitos fortes demais (impacto, sci-fi) roubam a fala: corte pela metade os que quem aprova apontar.
- Entrega a −14 LUFS. Se usar `alimiter` no ffmpeg, ponha `level=false`, senão ele sobe o ganho sozinho e estoura o pico.

### Encurtar sem estragar
| Quanto | Como |
|---|---|
| até ~5% | acelerar o vídeo inteiro, imperceptível: `exportar.py --acelerar 1.05` (por baixo: `setpts` + `rubberband` com tom e formantes preservados) |
| 7% | algumas pessoas percebem. 13% todo mundo percebe ("acelerado demais") |
| mais que isso | cortar frases inteiras (`--cortar 11,13`: a cena fica com duração zero e a animação não quebra) e depois acelerar no máximo 5% |

Exemplo real: 1:42 → 1:30 cortando 2 frases (−7 s) e acelerando 5%. Comandos em `guia/comandos-ffmpeg.md`.

---

## B. Personagem com IA

A IA anima melhor quando o prompt diz **como o corpo se move**, não só o que acontece. Use os 12 princípios da animação (Thomas e Johnston, *The Illusion of Life*):

| Princípio | No prompt |
|---|---|
| Comprimir e esticar | o peso amassa e estica o corpo ("the heavy box makes him squash as he lifts") |
| Antecipação | o movimento contrário antes da ação: agacha antes de correr, puxa antes de bater |
| Encenação | uma ideia por plano, silhueta legível no celular, terço de cima livre para o texto |
| Pose a pose | parta de um quadro-chave gerado antes (pose forte); a IA faz o meio |
| Continuidade e sobreposição | o que balança depois que ele para: roupa, cabelo, papel caindo |
| Aceleração e desaceleração | nada começa ou para seco |
| Arcos | braços, cabeça e objetos em curva |
| Ação secundária | um detalhe que reforça sem roubar o foco (vapor, gato, luz girando) |
| Tempo | comédia = pausa antes da piada (ele olha para a câmera) |
| Exagero | expressões grandes |
| Desenho sólido | sempre a mesma folha de personagem como entrada |
| Apelo | personagem simpático, mesmo o "vilão" |

**Prompt:** pose inicial (vem da imagem) → antecipação → ação principal → continuidade → pose final. Um movimento principal por clipe de 5–6 s e câmera simples (um empurrão *ou* uma panorâmica). Sempre "no text, no letters".

**Montagem:** clipes de 5 s raramente cabem na fala. Acelere o clipe só até caber na cena (`taxa = min(original, duração do clipe / duração da cena)`), nunca mais devagar do que o original. A tela do produto, os títulos e a cartela entram por código, por cima.

---

## C. Ilustração pintada em código (3D + pinceladas + personagem 2D)

Para um visual de pintura ou anime, sem gastar créditos. O caminho A dá cara de brinquedo; este não.

1. **Cenário no Blender por Python** (`pip install bpy`): perspectiva, luz e sombra corretas. Renderize também a profundidade.
2. **Repinte o render** em pinceladas, da larga à fina, seguindo o contorno. A fina só entra onde falta detalhe.
3. **Personagem em curvas 2D** (`skia-python`): cor chapada, sombra do lado oposto da luz, fio de luz só na borda iluminada, olhos pequenos. Rosto sem pincelada.
4. **Sombra projetada pela silhueta 2D**, com a perspectiva da câmera do 3D. Assim ela acompanha o movimento.
5. **Fundo pronto uma vez por plano** (luz acesa e apagada); por quadro, só personagem, sombra e partículas.

Regras: duas cores por plano, sombra de neve azul, luz com alcance limitado, névoa por distância. Personagem a 12 q/s e câmera a 24 q/s.

Armadilhas: `skia` já devolve a cor sem alfa multiplicado (dividir de novo cria contorno branco); o brilho deve sair da imagem composta, senão vaza cor na sombra.

---

## Armadilhas
- **Braço que atravessa o corpo:** braço girando só no ombro com ângulo fixo. O `Boneco` mira o braço do ombro até a mão-alvo.
- **`palavra não encontrada`:** é de propósito. A fala mudou, então atualize o marco, em vez de deixar animando no lugar errado.
- **Câmera pulando no fim:** uma cena cortada não tem plano. O `criaCamera` já pula para a última cena com fala.
- **Etiqueta cortada na borda:** a margem depende do tamanho do texto (já calculada em `Etiqueta`).
- **Quadros pretos no `verificar-entrega`** no corte para uma cartela escura são esperados. Trecho parado não é.
- **Prévia aprovada é congelada:** mudança de texto ou de voz só com pedido. Guarde a anterior em `anteriores/`.
