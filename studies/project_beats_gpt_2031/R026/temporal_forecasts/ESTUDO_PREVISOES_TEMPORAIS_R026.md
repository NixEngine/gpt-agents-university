# R026 — observar agora, prever um desfecho posterior

13 de dezembro de 2026 · bancada GPT · modelo próprio motivado pela proposta de Júnior.

## O que foi construído

O ensaio mantém fixo um desfecho futuro e produz previsões em quatro momentos anteriores. Cada emissão conserva um snapshot imutável da informação então disponível. O resultado é observado depois, em uma etapa separada, e as previsões antigas são avaliadas sem incorporar retrospectivamente a informação posterior.

Foram implementados dois modos: um declara probabilidades e calcula perdas de previsão; o outro conserva somente possibilidades e não recebe probabilidades inventadas. A aproximação do horizonte não garante redução de incerteza em toda trajetória individual. Uma inovação não observada pode conservar ambiguidade até perto do desfecho, enquanto uma notícia informativa pode elevar a incerteza no ramo que efetivamente se realiza.

## Mundo, disponibilidade e alvo

O mundo sintético possui quatro bits, R,P,Q,E, e 16 combinações. R representa um regime; A=P∧Q é um precursor; E é uma inovação. O desfecho desfavorável é:

\[
Y=R\land A\land E,
\qquad \text{observado na época-alvo }4.
\]

Na emissão 0, nenhum desses registros está disponível. R é observado na época 1; A na época 2. E se torna disponível na época 3, mas somente um dos protocolos dispõe de seu sensor. O protocolo “precursors_only” continua sem observar E. O protocolo “innovation_sensor” recebe E na época 3, antes de Y ocorrer na época 4.

Prever com E disponível não significa consultar o desfecho futuro. O sensor registra uma variável anterior, e o modelo declarado relaciona essa variável ao desfecho. Essa relação pode estar errada em uma aplicação real; aqui ela faz parte da definição explícita do mundo sintético.

## Conjunto de possibilidades e distribuição

O modo probabilístico assume inicialmente probabilidade 1/16 para cada mundo. A atualização conserva os mundos compatíveis com os registros disponíveis e renormaliza os pesos. A distribuição uniforme é uma premissa do ensaio, não uma estimativa obtida das frequências históricas.

O modo “possibilities_only” usa as mesmas relações de compatibilidade, mas retorna somente o conjunto de valores possíveis de Y. Seus campos de probabilidade e entropia permanecem ausentes. Nenhum escore de Brier é atribuído a esse conjunto.

Essa separação produz uma distinção relevante: **uma previsão pode mudar suas probabilidades sem mudar seu conjunto de possibilidades**. No ramo em que R=1 e A=1, as previsões sucessivas para Y=1 são 1/16, 1/8 e 1/2. O conjunto permanece {0,1} nos três momentos. Contar possibilidades não captura, sozinho, essa mudança na distribuição.

## História não determina automaticamente a distribuição futura

Preservamos um histórico sintético de oito registros completos sob o regime R=0, enumerando P,Q,E. Todos apresentam Y=0, de modo que a frequência histórica de Y=1 é zero.

Sob o regime futuro R=1, há um mundo com Y=1 entre oito mundos equiprováveis admitidos pelo modelo. Portanto, a probabilidade condicional declarada é 1/8, apesar da frequência histórica zero. A diferença decorre da condição de regime e da equação estrutural. Não se afirma que qualquer frequência passada possa ser ignorada, nem que o modelo futuro tenha sido confirmado por esse histórico.

Ao avaliar os oito casos futuros de R=1, usar sempre a probabilidade histórica zero produz perda média de Brier 1/8. Usar a probabilidade condicional 1/8 produz 7/64. Essa comparação é exata para os oito mundos definidos; não é uma estimativa de desempenho em uma população externa.

## O que acontece quando o horizonte se aproxima

No ramo R=1,A=1, a entropia binária aumenta aproximadamente de 0,337 bit para 0,544 bit e depois para 1 bit. O primeiro registro elimina a certeza de um regime que impediria Y=1; o segundo elimina um precursor que também impediria esse desfecho. A notícia torna Y=1 mais plausível e aproxima a distribuição de uma divisão equilibrada entre os dois resultados.

No protocolo sem sensor da inovação, essa ambiguidade permanece na emissão 3. No protocolo com sensor, E resolve Y sob o modelo. Em outros ramos, observar R=0 ou A=0 já reduz a incerteza a zero. Portanto, há trajetórias de redução, trajetórias de aumento e trechos de persistência.

Ao fazer a média uniforme sobre os 16 mundos, a entropia esperada diminui. Isso é diferente de exigir diminuição em cada notícia individual. O ensaio conserva os ramos completos e não seleciona apenas as trajetórias favoráveis.

## Avaliação posterior das previsões

Usamos a convenção de **perda positiva de Brier para um evento binário**, \((p-y)^2\): valores menores são melhores. Não usamos o sinal negativo de uma regra de recompensa nem a soma dos dois termos de uma representação por duas categorias, que acrescentaria um fator 2.

| Emissão | Perda média, sem observar E | Perda média, com sensor de E |
|---|---:|---:|
| 0 | 15/256 | 15/256 |
| 1 | 7/128 | 7/128 |
| 2 | 1/32 | 1/32 |
| 3 | 1/32 | 0 |

As perdas são calculadas com frações racionais, após a construção de todos os resultados posteriores. Cada escore conserva a previsão, sua época, o alvo, o resultado observado e o erro assinado. As 128 previsões sem probabilidades são registradas explicitamente como não pontuadas.

## Previsão e intervenção

Uma tabela separada examina a intervenção causal hipotética do(A=0), executada na época 3, com o objetivo de Y=0. Na equação estrutural declarada, essa substituição torna Y=0 em todos os 16 mundos. O resultado não é misturado aos escores das previsões observacionais.

A conclusão depende de A poder ser efetivamente manipulado e de a intervenção substituir apenas o termo especificado. Nenhuma capacidade real de intervenção, eficácia física ou custo foi medido. A tabela conserva tanto o resultado natural quanto o resultado sob a intervenção para cada mundo.

## Integridade temporal e limites

A função `predict` recebe somente o snapshot e o modo. Ela não recebe o identificador do mundo verdadeiro nem seu resultado. Cada candidato representa uma possibilidade do modelo, e seu desfecho é calculado pela equação declarada. Mundos com snapshots idênticos produzem previsões idênticas, mesmo quando seus resultados reais posteriores diferem.

Snapshots, registros e previsões usam estruturas imutáveis. Uma observação ainda indisponível, um campo com o próprio desfecho Y, uma emissão na época-alvo e uma coleção mutável de registros são recusados. As previsões são conferidas novamente após a pontuação para verificar que seus conteúdos permaneceram iguais.

O enumerador avalia 16 candidatos por previsão em todas as épocas. Essa é uma contagem de operações desta implementação, sem medição de tempo, energia ou custo de aquisição. Ela não sustenta uma lei universal entre custo e distância temporal do alvo.

## Execução e cobertura

A versão final passou **17/17 grupos de verificações do produtor**, preservando 256 previsões, 4.096 avaliações de candidatos, 16 resultados posteriores, 128 escores, 128 previsões não pontuadas, oito registros históricos e 16 casos de intervenção. Todos os candidatos rejeitados e todos os erros permanecem em CSV e JSONL.

A primeira versão também passou 17 grupos. Antes do congelamento foi acrescentada a rejeição explícita de coleções mutáveis e ampliada a verificação das estruturas congeladas. Código, resultado e hashes iniciais foram preservados; os dados de previsões e desfechos permanecem idênticos. As duas execuções não são somadas como novos casos. Revisão independente é uma etapa separada.

## Arquivos

[Requisitos](REQUIREMENTS.md), [código](temporal_forecasts.py), [resultados](results/RESULTS.json), [previsões completas](results/forecasts_all.csv), [todos os candidatos](results/candidate_checks_all_including_rejected.csv), [desfechos](results/outcomes_all.csv), [escores](results/scores_all.csv), [comparação de regimes](results/future_regime_comparison_all.csv), [intervenções](results/causal_intervention_all.csv) e [ramos ilustrativos](results/illustrative_branches.csv). Todos possuem versões JSONL correspondentes.
