# Revisão independente R026 — previsões temporais

## Resultado

**15/15 grupos de conferência independentes passaram**, após correção de uma falha no próprio revisor, preservada no histórico. Não encontrei divergência nos resultados publicados pelo produtor sob suas hipóteses declaradas. Os 17 grupos do produtor permanecem uma contagem separada.

Código do produtor conferido: SHA256 `58aaf7beebe544712f94d88e5f63360798413ea8d9a0e0f13f1d179e762ee5e8`. O revisor não importou nem executou esse código. Reconstruiu a inferência por conjuntos de bits, contagens e frações racionais; leu o código como texto para inspeção estática. O SHA foi novamente conferido ao final.

## O que foi verificado

Foram reconstruídas as 256 previsões, conferidas todas as 4.096 linhas de candidatos aceitos e rejeitados e recalculados os 128 escores. Os outros 128 registros realmente não recebem probabilidade, entropia ou Brier. Também foram conferidos 16 desfechos, oito linhas agregadas, oito registros históricos, oito comparações de regime, 16 intervenções e os dez pares CSV/JSONL completos.

As emissões 0, 1, 2 e 3 conservam o alvo 4. Os registros disponíveis seguem o protocolo: R aparece em 1, A em 2, E em 3 apenas no protocolo com sensor. Todos os snapshots gerados respeitam isso, seus hashes correspondem aos conteúdos e sua inferência foi reconstruída sem usar o identificador de verdade para escolher candidatos. O identificador serve apenas para ligar posteriormente previsão e desfecho.

A inspeção estática confirma que `predict` recebe snapshot e modo; não recebe o identificador verdadeiro nem a tabela posterior de resultados. Calcular Y de cada **candidato** é aplicar o modelo, não consultar Y verdadeiro. Snapshot, observação e previsão usam classes congeladas e os dados de entrada são valores simples. Essa é uma propriedade de uso normal do programa, sem garantia de resistência a adulteração ou de registro temporal externo.

## Probabilidade, possibilidade e tempo

Os conjuntos e probabilidades são consistentes com um modelo de 16 mundos equiprováveis. No ramo R=1,A=1, o suporte mantém {0,1}, enquanto p(Y=1) passa de 1/16 para 1/8 e depois 1/2. Isso confirma diretamente que suporte e distribuição são objetos diferentes.

O histórico R=0 tem frequência zero para Y=1. O valor futuro 1/8 resulta da lei Y=R∧P∧Q∧E e da distribuição uniforme assumidas. O histórico sozinho não fornece essa lei. O revisor preservou um contraexemplo: **Y=0, Y=R∧P∧Q∧E e Y=R** reproduzem os oito registros históricos, mas produzem probabilidades futuras 0, 1/8 e 1 sob R=1. O estudo do produtor já reconhece essa dependência; o contraexemplo a torna verificável.

Outro contraexemplo mantém todos os mundos possíveis, atribuindo peso 9 ao mundo 1111 e peso 1 a cada outro mundo. A probabilidade inicial passa de 1/16 para 3/8; sob R=1, passa de 1/8 para 9/16. Todos os pesos são positivos e o suporte continua {0,1}. A uniformidade é, portanto, uma escolha explícita, não consequência da contagem de possibilidades.

## Brier e entropia

As perdas positivas (p−y)² foram recalculadas exatamente:

| Emissão | Sem observar E | Com sensor de E |
|---|---:|---:|
| 0 | 15/256 | 15/256 |
| 1 | 7/128 | 7/128 |
| 2 | 1/32 | 1/32 |
| 3 | 1/32 | 0 |

No ramo 1111, a entropia sobe de aproximadamente 0,337290 para 0,543564 e 1 bit. Sem observar E, permanece 1 bit na emissão 3. A média uniforme cai de 0,337290 para 0,271782 e 0,125 bit; na emissão 3 permanece 0,125 sem E e cai a 0 com E. O comportamento de um ramo não foi confundido com a média sobre os mundos. Uma notícia pode aumentar a incerteza individual mesmo quando a informação esperada melhora.

Os resultados de do(A=0) foram mantidos separados dos escores observacionais. Sua conclusão Y=0 depende da substituição estrutural especificada e da manipulabilidade de A; não demonstra eficácia física.

## Rastros e melhorias possíveis

E é uma variável presente na definição do mundo, disponibilizada mais tarde. O ensaio modela **novidade para o observador**. Não demonstra surgimento de uma variável fisicamente ausente do espaço de possibilidades anterior.

O hash de snapshot vincula registros e tempos, mas não inclui a lei do modelo nem o prior. Esses estão recuperáveis no pacote pelo código, requisitos e manifesto. Para reutilização entre versões, convém adicionar a cada previsão um identificador explícito de modelo/prior e seu hash. Isso reduziria a dependência do contexto externo do pacote quando previsões fossem copiadas isoladamente. Não é divergência dos dados atuais.

O congelamento ocorreu em uma execução sintética. Não equivale a uma publicação com carimbo temporal confiável antes de um evento real. Na aplicação a ensaios físicos, o rastro de emissão e a chegada posterior do desfecho precisariam ser independentes.

## Falha preservada do revisor

A primeira execução falhou com `ZeroDivisionError`: o revisor usou a máscara 0x8888 para A, que corresponde a posições inadequadas na ordem R,P,Q,E. A máscara correta é 0xc0c0. Código inicial, falha e explicação foram preservados em `history/` e `REVIEW_EXECUTION_HISTORY.json`; a execução corrigida produziu 15/15. Nenhum arquivo do produtor foi alterado, e a falha do revisor não foi classificada como defeito do produtor.

Arquivos principais: `independent_review.py`, `INDEPENDENT_RESULTS.json`, `reconstructed_forecasts_all.jsonl`, `recomputed_scores_all.jsonl`, `counterexamples.json`. Os dados reconstruídos contêm todos os casos, sem seleção de previsões bem-sucedidas.
