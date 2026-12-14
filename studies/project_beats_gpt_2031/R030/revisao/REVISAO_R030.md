# Revisão independente R030

## Conclusão

**Oito de oito grupos de revisão passaram.** O revisor escreveu a derivação e o enumerador de referência antes de ler a implementação do produtor. Depois leu o código integralmente, comparou suas saídas com a enumeração independente e o reexecutou em outro diretório. Não foram encontradas discrepâncias nos objetos comparados. A revisão é interna entre agentes da mesma família e não constitui certificação externa, autenticação dos sensores ou validação física.

## Cobertura efetiva

| Objeto | Trabalho realizado | Resultado |
|---|---|---|
| Código `identificabilidade_chegada.py` | Leitura integral | Coerente com o modelo declarado |
| Perdas de políticas | Comparação exata das 950 linhas com referência independente | Todas iguais |
| Posteriores e massas de histórias | Comparação exata das 285 linhas | Todas iguais |
| Ótimos globais | Comparação nos 95 mundos avaliados, incluindo empates admissíveis | Todos iguais |
| Robustez | Comparação de 20 linhas, dez políticas em dois conjuntos de incerteza | Todas iguais |
| Limites analíticos | Família [9/20,9/10], limiar da ação no timeout 9/16 e da compra 43/80 | Confirmados |
| Manifesto do produtor | Oito arquivos, tamanho e SHA-256 | Todos conferem |
| Reexecução | Processo encerrou com código zero; nove arquivos comparados byte a byte | Todos idênticos |

Os 760 registros conjuntos e os 7.600 termos de risco foram preservados, contados e reproduzidos byte a byte. A auditoria independente comparou os riscos totais e as massas/posteriores, sem registrar uma asserção independente por cada um dos 7.600 termos. Os 95 mundos incluem dois nomeados que também aparecem na grade de 93 valores; não são 95 amostras independentes do mundo físico.

## Resultados confirmados

As probabilidades observáveis até o prazo são H=83/200, L=27/200 e timeout=9/20 nos dois mundos. O posterior do estado 1 após timeout muda de 1/9 para 7/9 porque os priors e as leis de chegada diferem. Em W1, a melhor decisão global é adquirir e usar MMA, com perda 177/2000. Em W2, é não adquirir e usar M, com perda 39/500. A política compradora ótima de W2, MMM, custa 79/1000 e é pior que sua alternativa sem aquisição.

Nos dois mundos, minimizar a maior perda absoluta seleciona adquirir MMA, enquanto minimizar o maior arrependimento entre planos determinísticos seleciona não adquirir M. O maior arrependimento desta última é 3/2000 na dupla e 7/2000 na família contínua inteira. Os máximos da família contínua são cobertos pelos extremos porque a perda de cada política é afim no prior e o arrependimento é convexo, obtido pela diferença entre uma função afim e o mínimo das funções afins. A grade interna fornece conferência adicional, mas a justificativa de cobertura contínua é analítica.

## Qualificações necessárias

1. A equivalência trata das três histórias disponíveis até o prazo. Não afirma igualdade de logs físicos completos, de sinais tardios ou de rótulos de referência obtidos posteriormente.
2. O prior é desconhecido no problema de identificação apresentado. Com prior interior conhecido, acurácia conhecida diferente de 1/2 e independência condicional mantida, as taxas de chegada podem ser identificadas pelas equações invertidas. A conclusão não é uma impossibilidade universal.
3. Todos os números são probabilidades e perdas declaradas do modelo. Nenhum deles é frequência medida na X9 ou calibração de sensor.
4. Custos são pagos mesmo no timeout. Nas alternativas sem aquisição, as variáveis latentes são apenas marginalizadas para calcular a perda; não fornecem informação ao agente.
5. O programa desempata a decisão global em favor de não adquirir. Em empate da ação dado o histórico, prefere A. Ambas as convenções são explícitas e coerentes com as saídas.

## Evidências reproduzíveis

`DERIVACAO_PREVIA.md`, `reviewer_exact.py`, `INDEPENDENT_EXPECTATIONS.json` e `PRECOMMIT_MANIFEST.json` preservam a derivação e os números de referência. `compare_producer.py` produz `AUDIT_R030.json`; o resultado conserva o hash do código produtor efetivamente revisado. `reexecution/` contém a repetição limpa; os dois arquivos de saída do processo são preservados.

Foram lidos também, integralmente, `ESTUDO_R030.md`, `PROTOCOLO_DE_AQUISICAO.md` e `PROVENIENCIA.json`. A redação conserva as qualificações acima, declara que não houve amostras empíricas ou simuladas e distingue probabilidades exatas de frequências medidas. Foi sugerido explicitar também o instante ou intervalo de validade do estado de referência no protocolo, para evitar associar retrospectivamente uma tentativa a um estado de outro instante. O produtor incorporou esse refinamento documental e a emenda foi inspecionada; o código e os dados permanecem idênticos aos auditados.
