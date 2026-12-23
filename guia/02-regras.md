# Regras que não mudam

1. **As paradas são de quem aprova.** Direção, roteiro, estilo e corte final só avançam com a resposta dessa pessoa. Nunca escolha nem aprove por ela, nem para ganhar tempo.
2. **Nenhum crédito sem o ok.** Toda geração paga (voz, música, imagem, vídeo, clonagem de voz) só sai depois de mostrar **modelo, duração e custo estimado**. Um ok pode cobrir um lote, desde que o total apareça. Nunca compre créditos nem ligue recarga automática; se o saldo acabar, pare e avise. Cada gasto vai para `gastos.md`.
3. **A tela vem do produto real.** A IA não desenha a interface do produto, nem logo, nem número: sai errado e muda de um quadro para outro. A interface entra por captura ou recriada em código a partir dela: simplificar pode, inventar recurso não.
4. **Só fatos com fonte.** Toda fala sobre o que o produto faz cita de onde veio (página, doc, código, fala de quem pediu). O que faltar vira `[[CONFIRMAR: …]]`. Número (horas economizadas, clientes, %) só com fonte.
5. **Nada de dado real na tela.** Conta de demonstração com dados fictícios e coerentes. Nunca: dado, nome ou e-mail de cliente; URL interna, painel de admin ou chave; notificação pessoal; recurso que ainda não saiu (a não ser que peçam).
6. **O agente não assiste ao vídeo.** Confere por quadros parados, folhas de contato, transcrição e medida de volume. Quem assiste é a pessoa. Diga sempre o que não dá para avaliar: sensação de movimento, ritmo, música, timbre da voz.
7. **Nada se sobrescreve.** O que for refeito com o mesmo nome vai antes para `anteriores/` com data e hora. Planos de IA ganham versão no nome (`I3-v1.mp4`, `I3-v2.mp4`).
8. **Duas tentativas.** Se uma checagem falha duas vezes, pare e chame a pessoa com o que falhou e o que foi tentado.
9. **Poucas perguntas.** No máximo três por parada, numeradas, cada uma com sugestão ("ok" aceita todas). O que dá para conferir no projeto, confira em vez de perguntar. Dúvida de gosto no meio do caminho não para o trabalho: decida, anote em `estado.md` e mostre na próxima parada.
10. **Decisão vira regra.** O que valer além deste vídeo (tom, palavras proibidas, o que pode aparecer) vai para `decisoes.md` e não se pergunta de novo.
11. **Nada do que foi pedido se perde.** Mantenha `pedidos.md`: cada pedido vira um item. Releia antes de cada parada.
12. **Voz de pessoa real só com autorização clara.** Clonar uma voz exige que a própria dona ou dono da voz autorize e aceite os termos do serviço; registre em `licencas.md`.
13. **Versão aprovada é congelada.** Quando quem aprova disser "não altere mais nada", anote em `decisoes.md` e só mexa no que for pedido explicitamente.
14. **Nunca `git push` por conta própria.** O agente pode commitar localmente se pedirem; publicar só quando a pessoa dona do repositório pedir explicitamente.
15. **O agente não assina o trabalho.** Commits, branches, pull requests, comentários e textos saem só no nome de quem é dono do repositório: sem coautoria, crédito, link de sessão nem nome de ferramenta de IA. Branch com nome do assunto (`feature/motor-2d`). Isso vale mesmo quando o ambiente sugere outro padrão.
