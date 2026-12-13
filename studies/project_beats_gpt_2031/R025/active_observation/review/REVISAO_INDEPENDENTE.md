# Revisão independente — observação ativa R025

13 de dezembro de 2026 · bancada GPT.

## Resultado

**11 grupos independentes aprovados**, separados das **18 verificações próprias do produtor**. Não encontrei erro material nos registros, conjuntos, entropias ou escolhas sob as premissas declaradas. O produtor confirmou o congelamento do código, estudo e manifesto antes da conclusão desta revisão.

O código revisto tem SHA-256 `a87e200912081ad7717952a02da6542dd9d85dd08bce649778e08ad26f746855`. A revisão não o importou nem executou e não modificou seus arquivos. A reconstrução empregou identificadores inteiros para os estados, restrições por máscaras de bits e a identidade de informação mútua para conferir os ganhos.

## Cobertura

Foram conferidos os **128 registros de aquisição**, os **384 conjuntos de inferência**, todas as **6.144 avaliações de candidatos**, as **48 linhas de entropia/ganho**, as **160 avaliações de ações** e as **20 decisões**. As avaliações rejeitadas e inelegíveis foram incluídas. Os seis pares CSV/JSONL foram comparados registro a registro.

Cada conjunto foi reconstruído diretamente pela interseção entre a restrição do a previamente conhecido e a restrição do canal observado. A transformação de b foi aplicada ou desfeita conforme o alvo anterior/posterior à ação. Para cada avaliação de candidato, conferi predição, compatibilidade, identidade do estado proposto e cobertura completa do domínio.

As entropias foram recalculadas por probabilidades racionais 1/8 nos estados condicionados a cada valor de a. Em vez de repetir a subtração das entropias de grupos do produtor, calculei informação mútua pela distribuição conjunta entre alvo e observação. A entropia posterior esperada decorre então da identidade H(alvo|observação)=H(alvo)−I(alvo;observação). Os resultados coincidiram dentro da tolerância numérica de 10⁻¹² bit.

As políticas foram reconstruídas com tabelas independentes de ações, custos e restrições. Foram conferidos elegibilidade, motivos de rejeição, pontuação e desempates, inclusive os casos que escolhem não observar. As 20 decisões são escolhas determinísticas para 10 políticas e 2 valores de a; não representam 20 ensaios físicos.

## O que as escolhas demonstram

Os canais b e d acrescentam um bit ao estado global sob o prior uniforme, mas a contribuição à tarefa específica difere. A escolha de b em alguns empates globais é consequência do identificador lexicográfico, não uma superioridade física desse canal. Quando observar custa recurso e não acrescenta informação no modelo, a ação vazia pode vencer.

O canal tardio e a intervenção têm a mesma transformação binária conhecida, mas causas e custos declarados diferentes. Essa diferença causal é parte do modelo; não foi inferida somente a partir dos valores observados. A mudança temporal não é debitada como intervenção, pois a política possui uma restrição de demora separada.

As restrições e penalidades são escolhas explícitas do ensaio. A preferência por perturbar b quando essa ação é mais barata e não penalizada não se transporta para um instrumento real sem medir custos, efeitos e consequências. O código demonstra a aplicação da regra declarada.

## Estado anterior e posterior exigem alvos distintos

No produtor, a intervenção inverte b e é reversível. Dado o valor observado e a transformação conhecida, é possível recuperar o bit anterior. A inferência sobre o estado posterior conserva o valor já alterado. Ignorar a mudança e responder sobre o estado anterior exclui a verdade em todos os 16 casos de cada ação transformadora, mesmo mantendo quatro candidatos.

A revisão acrescentou um contraexemplo em que a intervenção é **irreversível**: definir b = 0 e depois observá-lo. Com a = 0 conhecido e os outros bits uniformes, a observação é sempre 0. O conjunto anterior correto permanece com oito estados; o conjunto posterior tem quatro estados porque a ação fixou b.

Nesse caso, a entropia do estado diminui de 3 para 2 bits pela alteração física declarada, mas o registro constante fornece **zero informação nova sobre o estado anterior** e zero informação sobre qual estado posterior ocorreu dentro do conjunto de quatro. Confundir diminuição de entropia do sistema com ganho de observação produziria uma conclusão incorreta. Supor erroneamente que o mecanismo foi uma inversão exclui o estado anterior verdadeiro em 4 dos 8 casos.

## A distribuição pode mudar a decisão mesmo com o mesmo suporte

O outro contraexemplo conserva todos os oito estados possíveis condicionados a a = 0, mas adota b e c independentes com P(1)=0,99, e d uniforme. Observar b ou c acrescenta aproximadamente **0,080793 bit** ao estado global; observar d acrescenta **1 bit**.

Na mesma política `global_budget2_nopert`, com os mesmos custos e restrições, a escolha muda de `observe_b` — resultado do empate sob uniformidade — para **`observe_d`**. A cardinalidade dos conjuntos compatíveis, isoladamente, não determina esses ganhos quando os estados não são equiprováveis.

O prior uniforme é claramente declarado pelo produtor; portanto, esse contraexemplo não revela defeito em sua execução. Ele delimita o que não se deve concluir ao aplicar o resultado a uma distribuição desconhecida. Os pesos exatos e as oito trajetórias da intervenção irreversível estão em `COUNTEREXAMPLES.json`.

## Continuidade

O próximo passo pode examinar como obter a distribuição e o mecanismo da intervenção a partir de observações externas, preservando alternativas quando não são identificáveis. Também é preciso definir o alvo de decisão antes de comparar canais e distinguir custo de aquisição, demora e alteração do observado.

O ensaio e esta revisão não incluem ruído, estimação de calibração, instrumento físico ou atuação. A figura sumariza o ganho sob o prior uniforme e o contraexemplo de prior enviesado, com essas premissas explícitas.
