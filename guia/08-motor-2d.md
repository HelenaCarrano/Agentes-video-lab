# Motor 2D em código: animação com cara de gravura, sem créditos

`motor2d/` desenha, anima e exporta vídeo vertical só com Python (skia, numpy, opencv, ffmpeg). Nada é gerado por IA e nada custa crédito. Este guia existe para que **personagem, cenário ou cena nova partam de peças prontas**, sem redescobrir como se faz.

Instalar: `pip install skia-python opencv-python-headless numpy` (e `apt install libegl1 libgl1` se o skia reclamar). Rodar sempre da raiz do repositório.

| Quero | Onde | Comando |
|---|---|---|
| personagem novo | uma ficha em `motor2d/personagens.json` | `python -m motor2d.ficha NOME folha.png` |
| cenário novo | peças de `motor2d/cenario.py` + uma paleta | `python -m motor2d.filme CENA.py folha.png 0 24 48` |
| cena | um arquivo com `N`, `CORTES` e `quadro(f)` | `python -m motor2d.filme CENA.py saida.mp4` |
| pano ao vento | `motor2d/pano.py`; exemplo em `motor2d/exemplos/panos.py` | `python -m motor2d.filme motor2d/exemplos/panos.py folha.png 6 42 90` |
| cabelo comprido ao vento | `motor2d/cabelo.py`; exemplo em `motor2d/exemplos/cabelo_e_cachecol.py` | `python -m motor2d.filme motor2d/exemplos/cabelo_e_cachecol.py folha.png 10 34 72 90` |
| cachecol no pescoço | `motor2d/cachecol.py`; mesmo exemplo | idem |
| conferir | `motor2d/conferir.py` | `python -m motor2d.conferir saida.mp4 pasta --cortes 50,100` |

Modelo para copiar: `motor2d/exemplos/travessia.py` (personagem que anda, bicho, neve, luz de lanterna, 5 profundidades). Cenas de um vídeo ficam em `projetos/<nome>/cenas/`.

## Receita: personagem novo
1. **Ficha, não código.** Copie uma entrada de `personagens.json` e mude só o que difere de `base`: `tronco`, `cabeca`, `pescoco`, `largura`, `braco`, `manga.cai`, `cabelo` (`coque`, `chonmage`, `capuz`, `curto`), `obi`, `asa`, `estampa`, `cores`. Cada cor tem o par `_s` (sombra).
2. **Folha de modelo** (`motor2d.ficha`): sentado, curvado, em pé, andando, quatro expressões e a **silhueta**. Mostre a quem aprova antes de animar.
3. **Reprove se:** a silhueta não diz quem é; dois personagens da mesma cena têm a mesma silhueta; o pescoço parece coluna; o cabelo parece capacete; a roupa não acompanha o corpo quando ele curva.
4. Cabelo novo é uma função `cab_<nome>` em `rig.py`: uma massa única, 3 a 6 fios de sombra e uma mancha de luz. Fio por fio não funciona.

Tudo é desenhado olhando para +x, com o chão em y=0. Para virar: `c.scale(-1,1)`, e inverta o x da luz junto.

## Receita: cenário novo
1. **Uma fonte de luz visível ou com motivo** (lanterna, lua). A mesma posição alimenta `mapa_luz`, `brilho`, a direção de `estado(luz=...)` e `sombra_chao`. Luz sem dono é o que mais denuncia amadorismo.
2. **No mínimo quatro profundidades**, cada uma um `no_mundo(cam, fn, par)`: fundo (0,1 a 0,5), cenário (0,8 a 0,9), personagens (1), primeiro plano desfocado (1,3 a 1,5).
3. **Três valores separados:** fundo médio, personagem com contorno claro, moldura escura. Confira a folha em cinza.
4. **Duas ou três cores e uma quente** guardada para o que importa. Paleta é um `dict` passado para as peças.
5. Textura (`papel`) por cima de tudo; as lascas de tinta (`lascas=1`) só no cenário, nunca na pele.
6. Chão com estrutura em perspectiva (esteira, tábua, pegadas). Ruído solto não vira chão.

## Receita: cena
1. Escreva o que o espectador entende em cada plano, numa frase. Sem frase, o plano sai.
2. **Cada corte tem motivo:** aberto (onde) → detalhe (o gesto) → a câmera segue a ação → rosto (o que sente) → aberto (o que mudou). A câmera sempre anda um pouco, com `suave`.
3. Uma função por canal (`tronco(f)`, `cabeca(f)`, `mao1(f)`...). Pano, fita e cabelo **derivam** delas com `arrasto`; não ganham chaves próprias.
4. Olha a folha de 8 quadros, corrige, só então renderiza o filme.
5. Roda `conferir` e olha a `tira.png` (desenhos seguidos). Teleporte de objeto e braço que vira ao contrário só aparecem ali.

## Receita: pano ao vento (cachecol, capa, bandeira, cortina, vela)
**Não desenhe o balanço: simule a causa.** Curva desenhada à mão fica borracha; tecido simulado dobra, torce e cai sozinho.

```python
from motor2d.pano import Pano
pano = Pano(prende, vento, N, comp=236, larg=136)       # simula uma vez (uns 6 s para 12 s de vídeo) e guarda
pano.pinta(img, f, lambda q: q*escala+[x, y], (sombra, meio, luz))
```

1. `prende(t)` devolve as duas pontas da borda presa. Se a figura anda, elas andam junto: o atraso do pano nasce daí.
2. `vento(t)` é **uma função só para a cena inteira**: pano, cabelo, capim e som. É isso que faz tudo parecer do mesmo mundo.
3. Três cores: sombra escura, meio e luz clara. A ponta fica mais transparente que o lado preso (`alfa`).
4. Pinte o pano antes da gola ou da mão que o segura, para esconder a borda presa.

| Pano | `comp`, `larg` | `pregas` | `peso` | outros |
|---|---|---|---|---|
| cachecol, capa leve | 236, 136 | .45 | 1 | padrão |
| bandeira | 300, 165 | 1 | .7 | `abre=.15` |
| cortina | 300, 330 | .9 | 4 | `abre=0, cai=True`, vento × 0,4 |

**Limites:** o pano não sente o corpo nem ele mesmo, então pode atravessar em movimento brusco. Vento que cai ou volta em menos de 1 segundo embola o pano perto da borda presa: mude em 1,5 s ou mais. Resultado sempre igual para os mesmos números; mude `sem` para outro balanço.

## Receita: cabelo comprido ao vento
**Poucas mechas largas com inércia, nunca fio por fio.** Muitos fios finos viram uma cunha reta; cabelo calculado direto do vento, sem atraso, parece duro.

```python
from motor2d.cabelo import Cabelo
cab = Cabelo(vento, N, corpo=lambda t: altura_do_corpo(t))   # a mesma vento(t) do pano; corpo = sobe e desce do passo
cab.pinta(canvas, f, (x, y), escala)                         # (x, y): centro da cabeça
```

1. **Penteado é uma lista** (`LONGO`): raiz, comprimento, largura, ângulos, altura na massa, tom. Cinco mechas em S e dois fios soltos bastam. Mudar o penteado é mudar números.
2. **Ângulos:** a mecha cai pela nuca (uns 65°), deita no vento (uns 10°) e vira na ponta. Sair reto da cabeça parece vassoura.
3. **Atraso crescente da raiz à ponta:** cada pedaço é uma mola, firme na raiz e mole na ponta. Uma onda larga só, que passa pelas mechas de cima para baixo.
4. **O balanço do passo se dissolve ao longo do fio.** Se a cabeleira inteira sobe com a cabeça, ela treme.
5. **Meio-preso:** a parte de cima contorna a têmpora e sobe ao coque; o solto nasce atrás e mais escuro. O brilho começa no couro cabeludo; brilho que nasce no meio parece peruca.
6. **Meça antes de mexer:** `mede(cab, N, corpo)` dá amplitude da ponta, trocas de sentido por segundo e tremor. Bom: perto de 1 troca por segundo e tremor abaixo de 1%. Para ver suavidade em imagem parada, sobreponha uns 12 quadros da `linha(i, f)`.

## Receita: cachecol enrolado no pescoço
`Cachecol(pescoco, vento, N)` em `motor2d/cachecol.py`. **A volta e a cauda são um pano só:** a cauda é simulada presa na borda onde a volta acaba, e a emenda é alisada. Gola e cauda desenhadas separadas sempre parecem coladas.

- Ordem: `atras` → pescoço e cabeça → `frente` → cabelo solto por cima da gola.
- Duas voltas largas com uma dobra cada, a de dentro apoiada na de fora. Dobra miúda parece corda.
- A cauda desce em diagonal (`cai`) e passa por baixo do cabelo, senão os dois se embolam.

## Receita: roupa comprida em camadas (quimono, manto, vestido)
Ainda não é peça pronta do motor; é o que já se aprendeu.

- **Corpo em 3/4, não em perfil puro:** em perfil a manga tapa o tronco e tudo vira capa.
- **Uma malha do ombro à barra**, com a mesma função de pregas no peito e na saia. Blocos separados nunca parecem o mesmo pano.
- **Manga é um tubo simulado preso na cava**, em três camadas: parede de lá, mão, parede de cá. Prenda a frente ao braço com atrito leve, senão ela sobe e vira do avesso.
- **Braço solto ao lado**, balançando ao contrário da perna, com atraso em cadeia: ombro, cotovelo, punho.
- **Brilho decide o tecido:** luz clara em pano escuro parece cetim. Para algodão, a luz fica só um pouco acima da cor base, e quem desenha a dobra é o fundo escuro da prega.
- **Barra sem degrau:** onde a dobra de trás encontra o avesso, deixe só as ondas largas (corte as frequências altas em volta da barra).
- **Pano achatado pelo vento:** afaste os dois lados em profundidade, senão o de lá fura o de cá.
- **Andar calmo** é de 75 a 85 passos por minuto; 65 parece câmera lenta.
- Meça em **todos** os quadros (mão dentro da manga, escorregão do pé, degrau da barra), não só nos bonitos. Se duas versões dão números idênticos, o medidor carregou o arquivo errado.

## Os 12 princípios, em função do motor

| Princípio | Como se faz aqui | Erro comum |
|---|---|---|
| Achatar e esticar | `estica` no bicho, `resp` no tronco; volume constante | esticar gente como borracha |
| Antecipação | `gesto(...)`: vai uns 14% para o lado contrário, 5 a 7 quadros antes | todo gesto começa seco |
| Encenação | silhueta legível, uma ação por vez, o resto quase parado | gato, vapor e menina disputando o olho |
| Direto ou pose a pose | poses por chaves; vapor, neve e chama direto, por função do quadro | guardar estado entre quadros (quebra o paralelo) |
| Continuidade e sobreposição | `arrasto(fn, f, 5)`: manga e fita repetem o corpo com atraso; cabeça sai antes do tronco | tudo para no mesmo quadro |
| Aceleração e desaceleração | `poses`, `mola`; nunca interpolação reta | velocidade constante |
| Arcos | `arco(f, a, b, p0, p1, altura)` para mão e objeto | mão em linha reta |
| Ação secundária | piscar, respirar, orelha, rabo | animar a secundária mais que a principal |
| Tempo | personagem em `dois`, vapor em `tres`, câmera em todos os quadros | tudo a 24 desenhos: fica digital |
| Exagero | reverência de 27 graus, sobrancelha 1.0, arrepio do gato | exagero no rosto em estilo contido |
| Desenho sólido | `forma(..., som=)`: sombra dura do lado oposto à luz | sombra que não muda quando o corpo vira |
| Apelo | rosto quase vazio, um detalhe de cor, proporção clara | mais traço achando que é mais beleza |

**Pose segurada viva** (*moving hold*): parado nunca é congelado. `respira` no tronco, `piscada`, a fita ainda assentando. `conferir` acusa mais de 0,6 s sem mudança.

Fonte dos princípios: Frank Thomas e Ollie Johnston, *The Illusion of Life* (1981). A coluna do meio é a nossa tradução.

## Armadilhas já pagas
- **Braço muito dobrado** cruza o próprio contorno e vira espinho. O motor une braço, antebraço e pano; não volte ao contorno único.
- **Mão em sombra** com dedos soltos vira garra. Em silhueta a mão é inteira.
- **Xícara levada à boca** some na silhueta do rosto: afaste uns 35 px.
- **Desfocar camada com transparência** sem multiplicar pelo alfa cria halo escuro. `no_mundo(..., desfoque=)` já trata.
- **Pé que escorrega:** no motor o pé planta meio ciclo e recua 184 unidades por ciclo; o corpo tem de avançar o mesmo, vezes a escala (`PASSADA` no exemplo). Barra parada faz a caminhada parecer patinação: ela abre com o passo.
- **Manga comprida** é limitada ao chão pelo motor; se a mão descer demais, o pano dobra curto, não atravessa.
- **Objeto que muda de mão ou vai ao chão** precisa estar no mesmo ponto no quadro da troca. Desenhe-o parado em `Boneco.objeto(pose)`, nunca num número escrito à mão. Se `Boneco.mao(pose)` é diferente do alvo pedido, o braço não alcança: aproxime o alvo.
- **Bico, alça, boca:** calcule o ponto de contato pelo esqueleto (`Boneco.mao`, `Boneco.boca`); número chutado escapa quando a pose muda.
- **Render:** luz e brilho são campos suaves e podem ser calculados em resolução menor.

## O que ninguém mede por aqui
`conferir` acha congelamento, salto grande e corte esquecido. Salto pequeno (uns 45 px, visto na chaleira) passa: olhe a tira nos quadros de pegar e largar. Ritmo, graça, emoção e som são de quem assiste.
