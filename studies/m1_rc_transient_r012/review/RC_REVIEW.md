# Revisão focal da formulação — R012

Um ramo revisor separado recebeu o modelo e as definições do integrador, sem usar os resultados numéricos do executor como referência. A revisão foi matemática; não incluiu reexecução do código nem revisão externa por pessoa ou instituição.

## Resultado

1. A solução por segmento, com A=V_s−v₀, é v=V_s−A exp(−s/τ), i=A exp(−s/τ)/R. A integração fornece W_s=C V_s A(1−exp(−s/τ)) e W_R=C A²(1−exp(−2s/τ))/2. Os sinais estão coerentes com uma corrente positiva da fonte para a placa de referência.
2. Para Euler, Δv=h i/C. A energia entregue ao estado pela soma de potências é C v_n Δv; a variação calculada de U adiciona C(Δv)²/2. Assim, W_s−W_R−ΔU=−CΣ(Δv)²/2, ressalvado arredondamento. Esse defeito é numérico, não uma nova perda física.
3. O fator de desvio em relação ao equilíbrio é 1−h/τ. Há convergência para 0<h/τ<2; de 1 a 2, ela oscila. Para h/τ=2,5, o módulo 1,5 causa crescimento. A sequência esperada de quatro avanços é 0, 12,5, −6,25, 9,375, −14,0625 V. O defeito energético previsto é −650,634765625 µJ. Os resultados do executor correspondem a esses valores, até arredondamento.
4. O revisor destacou a fronteira de comutação: v permanece contínua, i muda. O produto conserva duas amostras no mesmo instante, rotuladas pelas etapas de carga/descarga, evitando comparar lados diferentes da descontinuidade.

## Verificação do executor

O runner executou cinco configurações e seis verificações significativas: redução do erro observado sob refinamento, limites de tensão nos casos finos, violação desses limites no controle, balanço da referência analítica, identidade discreta de energia e contabilidade de carga. Os checks passaram incluindo o reconhecimento da falha esperada. A figura PNG foi aberta e inspecionada quanto a unidades, continuidade da tensão, salto de corrente e balanço das curvas de energia.

## Limites da revisão

Não é validação de hardware, de um simulador de propósito geral ou da fidelidade de um capacitor real. A consistência dos livros de energia/carga do algoritmo não é evidência suficiente de fidelidade física, como o controle de falha demonstra. Os limites do modelo e os resultados de cada configuração continuam visíveis em README.md e results/summary.json.
