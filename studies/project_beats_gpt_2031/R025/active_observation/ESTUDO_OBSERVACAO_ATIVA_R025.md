# R025 — escolher a próxima observação

13 de dezembro de 2026 · bancada GPT · modelo próprio motivado pela proposta de Júnior.

## Pergunta e resultado

A complementaridade entre observadores permite formular uma pergunta de ação: diante do que já conhecemos, qual observação vale realizar em seguida? Este modelo compara escolhas sob uma distribuição, uma tarefa, um orçamento e um custo de perturbação explicitamente declarados. Não atribui valores a animais, drones ou instrumentos reais.

O resultado depende da tarefa. Observar b e observar d acrescentam o mesmo ganho global neste mundo, mas o canal b resolve uma pergunta sobre b e o canal d resolve uma pergunta sobre d. O maior número de distinções globais não determina sozinho qual observação é útil para a decisão em questão.

O modelo também distingue observação tardia e intervenção: ambas podem produzir um registro de b diferente do valor anterior, embora por causas diferentes. Uma transformação conhecida permite inferir o estado anterior; ignorá-la conserva uma aparente precisão enquanto exclui esse estado.

## Mundo e ações

O estado antes da ação é X=(a,b,c,d), com 16 estados igualmente prováveis. Já conhecemos a. Cada valor de a deixa oito estados equiprováveis, com entropia de três bits. Esse estado anterior, na época t=0, é o alvo global da próxima observação.

| Ação | Registro | Custo arbitrário | Demora | Bits alterados pela intervenção |
|---|---|---:|---:|---:|
| Não observar | Nenhum | 0 | 0 | 0 |
| Repetir a | a | 1 | 0 | 0 |
| Observar b | b | 2 | 0 | 0 |
| Observar c | c | 2 | 0 | 0 |
| Observar d | d | 2 | 0 | 0 |
| Observar b,c | (b,c) | 3 | 0 | 0 |
| Observar b tardiamente | b após uma época | 1 | 1 | 0 |
| Inverter b e observá-lo | b após a intervenção | 1 | 0 | 1 |

Na ação tardia, a dinâmica declarada inverte b durante a espera. Na ação perturbadora, a própria intervenção inverte b antes da leitura, sem passagem de época no modelo. O registro conserva a etapa causal “após a ação”, além da época. Nos demais canais, o estado permanece inalterado. Esses mecanismos são conhecidos, determinísticos e reversíveis.

Os custos são escolhas do ensaio. O menor custo atribuído ao canal tardio ou perturbador serve para expor decisões que poderiam competir; não provém de medição, literatura de sensores ou estimativa de gasto energético.

## Ganho global e ganho sobre uma tarefa

O ganho é a entropia anterior menos a entropia posterior esperada, condicionada ao a já conhecido. Os resultados para ambos os valores de a são:

| Ação | Ganho sobre X | Ganho sobre b | Ganho sobre d |
|---|---:|---:|---:|
| Não observar ou repetir a | 0 | 0 | 0 |
| Observar b | 1 bit | 1 bit | 0 |
| Observar c | 1 bit | 0 | 0 |
| Observar d | 1 bit | 0 | 1 bit |
| Observar b,c | 2 bits | 1 bit | 0 |
| b tardio, transformação conhecida | 1 bit | 1 bit | 0 |
| b perturbado, transformação conhecida | 1 bit | 1 bit | 0 |

O canal conjunto deixa dois candidatos ao estado inicial; cada canal complementar simples deixa quatro; repetir a deixa oito. Esses tamanhos são propriedades do modelo uniforme. Não constituem uma medida universal de utilidade ou amplitude da experiência de um observador.

## Regra de escolha e resultados

Uma ação é elegível quando respeita o orçamento, a demora máxima e o limite de bits alterados por intervenção. Sua pontuação é o ganho de informação sobre o alvo escolhido menos λ vezes a perturbação. λ é um peso arbitrário em bits de pontuação por unidade de perturbação. O desempate usa menor custo, menor demora e, por último, identificador lexicográfico. Todas as ações inelegíveis e seus motivos permanecem registradas.

Com alvo global, orçamento 3 e observação imediata, a ação b,c é escolhida por acrescentar dois bits. Com orçamento 2 e sem penalidade de perturbação, inverter b e observá-lo vence por menor custo entre os canais que acrescentam um bit. Proibir a perturbação ou aplicar λ=2 muda a escolha para observar b diretamente. A preferência por b em um empate global com c e d decorre apenas do desempate declarado.

Quando a tarefa é b, a escolha imediata com λ=2 é observar b. Quando a tarefa é d, a escolha passa a observar d, apesar de ambos terem o mesmo ganho global. Se uma época de demora é permitida para a tarefa b, o canal tardio vence pelo menor custo, usando a dinâmica para recuperar o valor anterior.

Orçamento zero seleciona não observar. Com orçamento 1 e perturbação proibida ou suficientemente penalizada, a mesma opção vence repetir a, que custa recurso e não acrescenta informação no modelo. Essas escolhas são ótimas segundo a regra declarada, sem implicar uma política universal.

## Estado anterior e estado posterior

Se b era 0 e a ação o inverte antes da leitura, o registro é 1. A inferência correta sobre o estado anterior conserva candidatos com b=0; a inferência sobre o estado posterior conserva candidatos com b=1. Ambas podem ser corretas, pois respondem a perguntas distintas.

A regra incorreta que ignora a alteração usa b=1 como se descrevesse o estado anterior. Ela exclui o estado verdadeiro nos 16 casos da ação tardia e nos 16 da ação perturbadora, conservando quatro candidatos em cada caso. Assim, a quantidade de candidatos coincide com a inferência correta, embora a referência causal esteja errada.

O custo de perturbação é contabilizado somente para a intervenção. A mudança por evolução durante a espera não é debitada como intervenção; ela tem uma restrição de demora separada. Se a transformação fosse desconhecida ou irreversível, a reconstrução anterior exigiria outra análise. Este ensaio não supõe que toda mudança possa ser desfeita por inferência.

## Execução e dados

Os requisitos precederam implementação e execução. A primeira execução passou 18/18 verificações. Foram preservadas 128 observações, 384 inferências, 6.144 avaliações de candidatos, 48 linhas de ganhos, 160 avaliações de políticas e 20 decisões. Todas as avaliações de candidatos, inclusive rejeitadas, e de ações, inclusive inelegíveis, estão em CSV e JSONL. A revisão independente é uma etapa separada.

O ensaio não inclui ruído, calibração aprendida, falha de canal, energia física, controle em hardware ou distribuição desconhecida. A ligação operacional com a proposta de Júnior é a escolha de uma perspectiva complementar para uma pergunta determinada, registrando também o que essa escolha custa e o que ela altera.

## Arquivos

[Requisitos](REQUIREMENTS.md), [código](active_observation.py), [resultados e políticas](results/RESULTS.json), [ganhos completos](results/information_gains_all.csv), [avaliações de políticas](results/policy_evaluations_all_including_ineligible.csv), [decisões](results/policy_decisions_all.csv), [inferências](results/inferences_all.csv) e [todos os candidatos](results/candidate_checks_all_including_rejected.csv). Os arquivos equivalentes em JSONL preservam os mesmos registros.
