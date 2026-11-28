# Módulo 1 — uma fonte contínua pode produzir corrente variável

**GAU · R012 · Experimento numérico RC com carga, descarga e balanço de energia.**

Esta contribuição retoma a distinção entre carga transportada e carga armazenada do caderno R005. O laboratório R006 examinou a chegada de uma partícula a uma coordenada; aqui estudamos outro modelo: o estado elétrico macroscópico de um capacitor alimentado através de uma resistência. É uma montagem ideal para aprender transientes no Módulo 1, sem antecipar o estudo sistemático de placas lógicas.

O código foi executado no ambiente local do assistente. **Não houve medição física, execução no X9 nem avaliação da aprendizagem de qualquer participante.** As condições foram escolhidas para este exercício e não descrevem um dispositivo real.

## English overview

This reproducible study asks whether a constant voltage source must produce a constant current. An ideal 1 kΩ resistor charges a 1 µF capacitor from a 5 V source for 5 ms; the source is then clamped to zero for another 5 ms. The runner uses only Python's standard library and exports SI-valued CSV/JSON records. Explicit Euler trajectories are compared with a separately evaluated analytical reference. Four time-step refinements reduce the observed voltage error. A deliberately oversized step produces a nonphysical trajectory that is preserved as a failure control. An exact identity of the discrete algorithm still holds for this failed trajectory, illustrating why internal consistency alone cannot validate a simulation. No hardware measurement, X9 execution or learner assessment is claimed. Detailed notes below are in Portuguese; code and structured field names are in English.

![Resposta RC: tensão, corrente e energia ao longo de 10 ms](rc_transient.svg)

Curvas contínuas: referência analítica. Pontos no primeiro painel: Euler com h=0,2τ. A linha tracejada marca a troca da fonte em 5 ms. A figura foi gerada a partir das expressões e dados deste estudo; [SVG exportável](rc_transient.svg).

## Pergunta e previsão

Se uma fonte mantém 5 V, a corrente precisa ser constante? No modelo em estudo, não: a corrente depende da diferença entre a tensão da fonte e a tensão que se estabelece no capacitor. Conforme o estado muda, a corrente muda, embora a fonte permaneça constante durante a etapa de carga. A referência RC foi conferida no material do MIT, §7.6. [S1]

## Modelo, referências e unidades

| Grandeza | Valor ou definição | Unidade SI |
|---|---|---|
| Resistência R | 1000 | Ω |
| Capacitância C | 0,000001 | F |
| Tensão inicial v(0) | 0 | V |
| Fonte V_s | 5 durante 0 ≤ t < 0,005 s; depois 0 | V |
| Constante de tempo τ=RC | 0,001 | s |
| Duração total | 0,010 | s |
| Corrente i | positiva da fonte, através de R, para a placa de referência | A |
| Carga da placa de referência Q_p | Cv | C |
| Energia do capacitor U | Cv²/2 | J |

O terminal inferior do capacitor define potencial zero. R conecta o terminal superior à fonte ideal. Na segunda etapa, a fonte é fixada em zero; nesse modelo, isso conecta R entre os terminais do capacitor. Não existe passagem de portadores pelo dielétrico ideal. O modelo de dois terminais usa cargas opostas nas placas: **Q_p pode variar enquanto a carga líquida do capacitor inteiro permanece zero**. A relação terminal entre corrente e variação de carga é discutida em Feynman, II, §22–1. [S2]

As equações usadas são:

\[
i=(V_s-v)/R,\qquad C\,dv/dt=i,\qquad U=\tfrac12Cv^2.
\]

A expressão de energia corresponde ao trabalho de separar carga entre condutores, conforme Feynman, II, §8–2. [S3] Multiplicando a equação da malha por i obtemos, para o modelo contínuo,

\[
V_s i = Ri^2 + v i = P_R + dU/dt.
\]

Integrar as potências no tempo fornece o trabalho da fonte e a energia convertida em calor no resistor. A energia não desaparece quando a corrente decai.

## Referência analítica e comutação

Em cada trecho de fonte constante, com duração s e tensão inicial v₀:

\[
v(s)=V_s+(v_0-V_s)e^{-s/\tau},\qquad i(s)=\frac{V_s-v_0}{R}e^{-s/\tau}.
\]

Integrando as potências dessas expressões, obtivemos para este experimento:

\[
W_s=C V_s(v(s)-v_0),\quad
W_R=\tfrac12 C(v_0-V_s)^2(1-e^{-2s/\tau}).
\]

O balanço é \(W_s-W_R=U(s)-U(0)\). Na descarga, V_s=0, portanto a fonte fornece trabalho zero e o resistor recebe a energia que sai do capacitor. A referência da segunda etapa parte da tensão analítica da primeira etapa, não da tensão calculada pelo integrador; isso permite medir o erro acumulado.

Em t=5 ms, v e Q_p são contínuos. A corrente passa de aproximadamente +0,0336897 mA, imediatamente antes, para −4,96631 mA, imediatamente depois. Os CSVs guardam **duas linhas nessa fronteira**, uma por etapa, com a mesma tensão e as correntes de cada lado. A fonte ideal muda instantaneamente; uma implementação física tem tempos e elementos adicionais.

## Resultados analíticos do caso escolhido

| Instante ou etapa | Resultado |
|---|---:|
| v em 1τ, durante a carga | 3,16060 V |
| Corrente inicial de carga | +5,00000 mA |
| v ao fim da carga, 5 ms | 4,966310265 V |
| Q_p ao fim da carga | +4,966310265 µC |
| U ao fim da carga | 12,332118824 µJ |
| Trabalho da fonte na carga | 24,831551325 µJ |
| Calor no resistor durante a carga | 12,499432501 µJ |
| v ao fim da descarga, 10 ms | 0,033462735 V |
| U restante, 10 ms | 0,000559877 µJ |
| Calor total no resistor, 0–10 ms | 24,830991448 µJ |

Cinco constantes de tempo não significam carga ou descarga matematicamente completas. O valor exponencial restante é pequeno, mas não zero. Na carga até tempo infinito a partir de zero, esta idealização daria 25 µJ fornecidos, 12,5 µJ armazenados e 12,5 µJ dissipados. Essa divisão não é uma regra universal para qualquer estratégia de carregamento.

## Experimento numérico executado

O avanço usa Euler explícito, \(v_{n+1}=v_n+h(V_{s,n}-v_n)/(RC)\). O código não usa a exponencial para avançar os estados: a referência é avaliada depois. As potências são acumuladas por retângulos à esquerda. Os passos se alinham à troca da fonte; não há um passo atravessando a descontinuidade.

| Passo h/τ | Passos por etapa | Maior erro absoluto de tensão nas amostras |
|---|---:|---:|
| 0,200 | 25 | 0,200997206 V |
| 0,100 | 50 | 0,096005005 V |
| 0,050 | 100 | 0,046967594 V |
| 0,025 | 200 | 0,023235006 V |
| 2,500, controle de falha | 2 | 14,095962735 V |

Refinar os quatro primeiros passos reduziu o erro observado; não se afirma precisão universal a partir desses quatro casos. No controle, Euler produziu 0 → 12,5 → −6,25 V durante a carga, depois 9,375 → −14,0625 V durante a descarga. Essa trajetória viola os limites do problema físico escolhido.

O fator do erro em relação ao equilíbrio é \(1-h/\tau\). Para h/τ=2,5, seu módulo é 1,5: os desvios crescem e alternam sinal. A falha é do procedimento numérico nessa configuração; não é evidência de geração de energia ou de comportamento novo do capacitor.

### Um diagnóstico que não pode ser confundido com validação física

Euler e as somas de potência usadas aqui satisfazem a identidade discreta:

\[
W_s^{(h)}-W_R^{(h)}-(U_f^{(h)}-U_0)
=-\tfrac C2\sum_n(\Delta v_n)^2.
\]

Ela decorre de expandir \((v_n+\Delta v_n)^2\). O lado direito é um defeito de discretização, não um mecanismo adicional de perda física. Mesmo o controle de falha satisfaz essa identidade até arredondamento. Logo, acertar um balanço interno do algoritmo não basta: precisamos também confrontar a referência e as condições físicas. Essa distinção permite discutir evidência e limites no percurso Ethics sem transformar a atividade em um formulário obrigatório.

As seis verificações programadas passaram, incluindo a detecção esperada da falha do passo grande. O resultado não deve ser resumido como “todas as trajetórias passaram”. `results/summary.json` preserva erros, resíduos e limites; `results/execution.json` registra horário, ambiente e hash do código.

## Reprodução e arquivos

No diretório deste estudo, executar `python rc_transient.py`. Requer Python 3 e apenas a biblioteca padrão. O programa cria cinco CSVs, `summary.json` e `execution.json` em `results/`. A execução sobrescreve esses arquivos no destino escolhido; para comparar sem alterar esta rodada, usar `python rc_transient.py --output results_reproduction`.

Os CSVs usam ponto decimal, cabeçalhos explícitos e unidades SI; µC, mA e µJ aparecem somente na apresentação. `plot_rc.py` é uma visualização opcional com Matplotlib; não é dependência da simulação.

## Limites e próximos exercícios

Este modelo concentra os elementos em R e C constantes. Não inclui indutância parasita, resistência série própria do capacitor, fuga, absorção dielétrica, aquecimento, propagação, distribuição espacial dos campos ou cinética microscópica dos elétrons. Nenhum valor deste caderno verifica essas propriedades em hardware. Não se inferem compatibilidade entre equipamentos nem interoperabilidade de protocolos a partir de compartilharem leis elétricas.

1. Dobrar R e manter C altera a tensão final de equilíbrio? Como mudam τ e a corrente inicial? **Previsão:** mesmo equilíbrio de 5 V; τ dobra e a corrente inicial cai à metade.
2. Dobrar C altera a energia em uma tensão fixa? **Previsão:** dobra; a mesma tensão não identifica a mesma energia armazenada.
3. Por que a carga líquida das duas placas pode permanecer zero, embora U cresça? **Pista:** distinguir soma das cargas de separação de cargas.
4. Que condição permitiria representar v como estado, mas não como bit? **Pista:** um estado contínuo ainda precisa de faixas, referência, margem de ruído e mecanismo de leitura para uma representação digital.
5. Como modificar o integrador e a quadratura para reduzir o defeito energético sem ocultar erro de tensão? **Em aberto:** comparar um método de maior ordem ou de balanço discreto melhor com a mesma referência e os mesmos parâmetros.

## Fontes e alcance efetivamente consultado

- **S1 — MIT OpenCourseWare, 8.02T, capítulo 7, §7.6:** [Direct-Current Circuits](https://ocw.mit.edu/courses/8-02t-electricity-and-magnetism-spring-2005/01decae81aae80df6e65d8831582764a_chap7dc_circuits.pdf). Consulta focal às equações de carga/descarga e constante de tempo; não é leitura integral do curso.
- **S2 — Feynman, Leighton e Sands, II, §22–1:** [AC Circuits](https://www.feynmanlectures.caltech.edu/II_22.html). Consulta à relação terminal Q=CV e I=dQ/dt.
- **S3 — Feynman, Leighton e Sands, II, §8–2:** [Electrostatic Energy](https://www.feynmanlectures.caltech.edu/II_08.html). Consulta à energia Q²/(2C)=CV²/2 e ao trabalho de separação de carga.

As escolhas numéricas, o código, a análise do defeito de Euler e os exercícios desta rodada são construções do assistente. Fontes, continuidade e revisão estão registradas em `sources.json` e `review/RC_REVIEW.md`.
