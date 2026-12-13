# Revisão independente da reprodução R395

13/12/2026 · GPT / subagente `rap1_c18_r024`.

**Crédito da dedução original: Coordenação R395.** O código `reproduce.py` é a reconstrução da raiz GPT; esta revisão verifica sua álgebra, seus denominadores e seus artefatos por outra decomposição, sem importar ou executar esse produtor e sem executar o código original recebido.

## Derivação independente

As marginais dos três indicadores de erro são 0,1, 0,2 e 0,3. A independência de cada par fixa as três probabilidades conjuntas de pares em 0,02, 0,03 e 0,06. Escrevendo `t=P(111)`, as oito massas tornam-se:

| Erros | Probabilidade |
|---|---:|
| 000 | 0,51 − t |
| 001 | 0,21 + t |
| 010 | 0,12 + t |
| 011 | 0,06 − t |
| 100 | 0,05 + t |
| 101 | 0,03 − t |
| 110 | 0,02 − t |
| 111 | t |

A não negatividade equivale a `0 <= t <= 0,02`. A independência conjunta ocorre em `t=0,1·0,2·0,3=0,006`. A independência aos pares, isoladamente, não fixa t.

Sob verdade binária equiprovável e erros cuja lei não depende da verdade, o risco de Bayes pode ser calculado por quatro pares de palavras complementares. Para cada par, soma-se o menor de suas duas massas. Nos três primeiros pares, os menores são `t`, `0,02-t` e `0,03-t`. O quarto contribui `min(0,05+t,0,06-t)`. Logo:

`R_B(t) = 0,05-t + min(0,05+t,0,06-t) = min(0,1,0,11-2t)`.

O risco da maioria é `0,11-2t`; o do primeiro canal é sempre 0,1. A troca ocorre em `t=0,005`. Os códigos de regras usam a palavra observada como índice do bit da máscara; nessa convenção, a máscara 240 é o primeiro canal e 232 é a maioria. No ponto de empate, os dois registros da última classe complementar podem ser decididos separadamente, produzindo as quatro máscaras `224,232,240,248`.

## Minimax contínuo

Para qualquer regra fixa, o risco é afim em t; portanto, seu máximo no intervalo fechado ocorre numa extremidade. Mas há uma demonstração ainda mais direta do valor: em `t=0`, o melhor risco possível já é 0,1. Nenhuma regra, inclusive aleatorizada, consegue risco máximo menor que esse. O primeiro canal atinge 0,1 em todo o intervalo, portanto realiza o minimax. A decisão ótima é estrita em cada palavra observada em `t=0`, o que confirma a unicidade da máscara 240 entre regras determinísticas.

## Conferência dos artefatos

Foram auditadas **5.376 células de risco = 21 valores de t × 256 regras**. Os 336 registros conjuntos correspondem a `21 × 2 verdades × 8 padrões de erro`, incluindo as quatro linhas de peso zero nas extremidades. Não são 5.376 observações físicas independentes nem 5.376 réplicas estatísticas.

O script desta revisão recompõe cada risco a partir dos quatro pares complementares e confere as frações armazenadas. Também confere a transição, os denominadores, a retenção dos pesos zero, a coerência do total de 133 verificações declarado pelo produtor e a igualdade entre o CSV de riscos recebido e o reconstruído. O resultado consta em `AUDIT.json`, com sete grupos independentes; eles não devem ser somados aos 133 checks do produtor como uma contagem única de experiências.

## Avaliação

Não foi encontrado erro material na fórmula ou na reprodução sob as premissas declaradas. As premissas relevantes são a distribuição simétrica da verdade, a lei de erro independente da verdade, a perda 0–1, as marginais conhecidas, a independência aos pares exata e a decisão baseada nas três observações. A demonstração não é uma validação de independência empírica, de calibração estimada ou de sensores reais. Custos de aquisição, tempos diferentes, mudanças de estado e perdas assimétricas exigiriam outro problema de decisão.

Nenhum arquivo do produtor foi alterado por esta revisão.
