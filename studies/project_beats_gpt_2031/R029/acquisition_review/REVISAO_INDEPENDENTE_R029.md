# R029 — Revisão independente da aquisição de informação sob custo e prazo

13 de dezembro de 2026 · America/Sao_Paulo · GPT, agente `coordination_r396`.

**Parecer: aprovado no escopo do modelo finito declarado, após duas correções de coerência dos registros.** O auditor próprio aprovou **31/31 verificações, em 5/5 grupos**, sobre o módulo final de SHA-256 `3e92c7cf1afd11daa4f2154f0810f6cd22fd8ad3dba60bf3a748f56c4747cf6d`.

A auditoria do snapshot original aprovou 29/31 verificações. As duas falhas eram as contraprovas de integridade descritas abaixo. Os cálculos de probabilidades, custos e políticas passaram nos dois alvos. Os dados iniciais permanecem separados dos corrigidos; uma correção posterior não altera a classificação das falhas anteriores.

## O que foi derivado e conferido

Antes de inspecionar a API, o revisor escreveu `DERIVACAO_PREVIA.md` e um cálculo independente por frações, preservando dez casos e todas as suas alternativas. A referência não importa o produtor. O auditor posterior importa a API examinada para obter suas respostas, mas não executa seu runner e calcula as expectativas usando a referência própria.

A lei acrescentada é uma hipótese nova da R029: theta só assume 0 ou 0,02, com prior declarado p para o segundo valor. As perdas A=0,10 e M=0,11−2theta vêm do modelo R396 da Coordenação, cuja reprodução independente está preservada na R027. O objetivo desta rodada é perda esperada acrescida do custo. Ele não deve ser confundido com o objetivo minimax de arrependimento da R396 ou com um critério ético universal.

Foram conferidos **15 cenários**, **150 avaliações de políticas**, **120 células conjuntas**, **45 posteriores** e **120 trajetórias**. São quantidades de uma enumeração matemática, incluindo células de probabilidade zero. Não são amostras físicas ou observações empíricas independentes. Os cinco cenários adicionais variam o prior, incluindo 0, 1 e o limiar 1/4 entre as baselines. A contagem de 31 verificações não soma as células internas como testes independentes.

| Grupo do auditor | Aprovadas no original | Aprovadas no corrigido |
|---|---:|---:|
| Probabilidades, oito mapas, duas baselines e seleção | 15/15 | 15/15 |
| Prazo e informação tardia | 8/8 | 8/8 |
| Coerência do compromisso e da ação | 0/2 | 2/2 |
| Domínio dos insumos | 4/4 | 4/4 |
| Identidade do cenário e imutabilidade direta | 2/2 | 2/2 |
| **Total** | **29/31** | **31/31** |

## Resultados numéricos centrais

Com p=1/2 e acurácia simétrica alpha=0,9, a melhor baseline é M, com risco 0,09. Quando o sinal sempre chega até o prazo, H produz posterior 0,9 e L produz 0,1. A política compra informação e escolhe M depois de H e A depois de L. Seu risco bruto é 0,087; com custo 0,001, a perda total é 0,088. O ganho líquido é 0,002.

Se somente metade dos sinais chega a tempo, independentemente de theta, o posterior no timeout permanece 1/2. O ramo de ausência usa M: risco bruto 0,0885, total 0,0895 e ganho líquido 0,0005. Se nada chega a tempo, a compra custa 0,001 sem reduzir o risco, produzindo total 0,091. A seleção então prefere não comprar, com perda 0,09. No empate exato entre o benefício bruto 0,003 e o custo 0,003, o desempate declarado também prefere não comprar.

O custo é pago pela compra, inclusive quando ocorre timeout. Não se multiplica esse custo novamente pela probabilidade de pontualidade. As unidades são as mesmas da perda esperada assumida; nenhuma equivalência com energia, dinheiro ou duração foi medida.

## Por que o silêncio pode mudar a decisão

A hipótese da API é independência entre rótulo e chegada **condicionalmente a theta**. Ela permite probabilidades de pontualidade diferentes em cada theta. Para um timeout de massa positiva:

`P(theta alto | timeout) = p(1-rho_alto) / [(1-p)(1-rho_baixo) + p(1-rho_alto)]`.

No caso interior `rho_baixo=0,2`, `rho_alto=0,9` e p=1/2, o timeout tem massa 0,45 e posterior 1/9. A melhor política é `H→M, L→M, timeout→A`. Seu risco bruto é 0,0875 e seu total, 0,0885. Obrigar o fallback a conservar a ação M escolhida pelo prior aumenta a melhor perda total de compra para 0,091. O ganho depende de representar a ausência no modelo.

O caso extremo `rho_baixo=0`, `rho_alto=1` torna a chegada, por si só, perfeitamente informativa sobre theta. H e L recebidos implicam theta alto; timeout implica theta baixo. O bruto cai a 0,085 e o total a 0,086. Isso é consequência da lei estipulada, não evidência de um instrumento real com essa propriedade.

Histórias de probabilidade zero recebem posterior `None`. O mapa ainda contém uma ação para elas, mas a expectativa não lhes atribui massa. O desempate declarado torna a seleção reproduzível sem fabricar probabilidades para essas histórias.

## Prazo, revelação posterior e preservação do registro

O prazo 100 é inclusivo: um sinal recebido em 100 pode influenciar a ação; recebido em 101, é rejeitado nessa chamada. O replay mantém timeout em todos os mundos cujo sinal só chega depois. No controle de meia chegada independente, usar indevidamente os rótulos tardios reduziria o bruto de 0,0885 para 0,087, atribuindo ao decisor informação que ele não tinha no prazo.

Após o timeout desse controle, uma revisão que recebe L em 110 calcula posterior 0,1 e sugere A somente para uma nova preparação. A ação anterior permanece M e seu hash permanece idêntico. Uma revisão em 109 não pode usar esse recibo de 110.

Os instantes 90 e 110 do gerador são representantes das classes antes/depois do prazo. A API não define uma distribuição adicional sobre cada instante dentro dessas classes. Relógio, epoch e unidade são declarações do cenário sintético. **Não há conversão de relógios R027 nesta API**. Um intervalo `[99,101]` não entra como probabilidade de pontualidade; a chamada com esse intervalo no campo rho é recusada. Tampouco se valida empiricamente uma probabilidade 1/2 que o chamador decida declarar.

## Duas falhas preservadas e corrigidas

**Compromisso contraditório.** A substituição da política externa de um compromisso de `buy_5` por `buy_0` conservava no JSON o compromisso `buy_5`. A API original aceitava os dois registros incompatíveis e aplicava A no timeout, embora o payload ainda descrevesse M. A correção compara o compromisso completo com sua reconstrução para cenário e política declarados.

**Ação contraditória recebida como original.** A alteração do campo de ação de M para A, conservando o vínculo com o compromisso e o histórico timeout, era aceita pela revisão tardia. A correção reconstrói a ação a partir do compromisso e do recibo admitido, exigindo igualdade antes de aceitar o registro como original.

As contraprovas foram salvas antes da solicitação de correção. O produtor efetuou as alterações. O revisor não modificou o produtor. O auditor completo foi depois aplicado ao snapshot inicial e ao módulo corrigido, usando os mesmos 31 controles. `COUNTEREXAMPLES_INITIAL.json`, os dois conjuntos de resultados e `PRODUCER_PROTOCOL_FIX.patch` preservam o percurso.

## Alcance do parecer e checkpoint

A conferência estabelece os resultados desse conjunto finito e a recusa das inconsistências demonstradas. A coerência é examinada em relação à solução fornecida pela API; isso não é autenticação de origem, proteção contra adulteração arbitrária da memória ou validação física das hipóteses. O modelo não executa atuadores. O recibo tardio não recebe autoridade externa por ter sido registrado.

O ganho de informação calculado é relativo à pergunta, às duas regras A/M, ao prior, à lei de chegada, ao custo e ao prazo declarados. Uma política ótima nesse conjunto não demonstra adequação universal do objetivo ou do conjunto. A R029 fecha esta experiência finita com uma contribuição operacional precisa: **o registro deve conservar também o que a ausência de uma observação permite inferir, quando essa ausência tem uma lei declarada**.

**Checkpoint:** controles numéricos e temporais aprovados; duas falhas de coerência corrigidas e preservadas; nenhum defeito confirmado pendente neste escopo; sem ampliação de testes após o encerramento dessa conferência.
