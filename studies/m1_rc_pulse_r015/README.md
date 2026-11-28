# Módulo 1 — a mesma média, outra trajetória

**GAU · R015 · Onda quadrada unipolar, memória do capacitor e regime periódico.**

O caderno R014 separou uma senoide permanente da história de partida. Aqui fazemos outra pergunta: o que se conserva, e o que se perde, quando uma fonte que alterna entre 0 V e 5 V é substituída por sua média de 2,5 V?

O estudo usa um modelo ideal RC e soluções exponenciais por trechos. Não houve medição em placa, execução na bancada X9 ou avaliação de participantes. Há três períodos examinados: 0,5 ms, 2 ms e 10 ms. O código e os resultados ficam disponíveis para reprodução e alteração.

## 1. Circuito, onda e convenção

R = 1 kΩ, C = 1 µF e τ = RC = 1 ms. A fonte vale V = 5 V durante a primeira metade de cada período T e zero durante a segunda. O ciclo de trabalho é 50%. O capacitor começa descarregado, vC(0) = 0.

A corrente convencional positiva entra no terminal positivo de referência do capacitor:

$$
i=C\frac{dv_C}{dt},\qquad v_s=Ri+v_C,
\qquad \tau\frac{dv_C}{dt}+v_C=v_s.
$$

Na comutação, a tensão do capacitor é contínua neste modelo: a resistência limita a corrente, e não há impulso de carga. A fonte e a corrente podem saltar. A corrente tem salto de −5 mA na passagem 5→0 V e +5 mA na passagem 0→5 V. Os dois lados de uma mudança devem continuar distinguíveis nos dados.

## 2. Cada trecho tem uma solução simples

Para uma fonte constante U e uma tensão inicial v0 no começo de um trecho, a solução é:

$$
v_C(s)=U+(v_0-U)e^{-s/\tau},\qquad 0\leq s\leq T/2.
$$

A substituição na equação diferencial confirma o resultado; s é o tempo contado desde o início daquele trecho. A exponencial tem argumento sem unidade. O termo v0 carrega a condição herdada do trecho anterior.

Defina:

$$
a=e^{-T/(2\tau)}.
$$

Se xn é a tensão no começo do ciclo n, a tensão ao fim da metade alta é:

$$
y_n=V+(x_n-V)a=V(1-a)+ax_n.
$$

Na metade baixa, ela cai por um fator a. Assim, o mapa de um ciclo completo é:

$$
\boxed{x_{n+1}=a^2x_n+aV(1-a).}
$$

Como 0 < a² < 1 para R, C e T positivos, diferenças entre condições iniciais diminuem por esse fator a cada período. A dedução é uma recorrência afim; não exige aproximar a fonte por uma senoide.

## 3. O ponto fixo é o começo do regime periódico

No regime periódico, o início e o fim de um ciclo têm a mesma tensão. Resolver x* = a²x* + aV(1−a) fornece:

$$
v_{\min}=\frac{Va}{1+a},\qquad
v_{\max}=\frac{V}{1+a}.
$$

O ripple, definido aqui como máximo menos mínimo, é:

$$
\Delta v_{pp}=V\frac{1-a}{1+a}
=V\tanh\left(\frac{T}{4\tau}\right).
$$

| Período T | Frequência | Mínimo permanente | Máximo permanente | Ripple pico a pico |
| ---: | ---: | ---: | ---: | ---: |
| 0,5 ms | 2.000 Hz | 2,189117 V | 2,810883 V | 0,621765 V |
| 2 ms | 500 Hz | 1,344707 V | 3,655293 V | 2,310586 V |
| 10 ms | 100 Hz | 0,033464 V | 4,966536 V | 4,933071 V |

Esses números são resultados do modelo e das fórmulas deste caderno. Para T pequeno em relação a τ, Δvpp ≈ VT/(4τ): o capacitor varia pouco em um ciclo. Para T grande em relação a τ, aproxima-se mais dos níveis 0 V e 5 V em cada metade. Uma onda quadrada contém várias componentes de frequência; o ganho de uma única senoide do R014 não fornece sozinho esses extremos.

## 4. A partida se aproxima desse ciclo

Para x0 = 0, o início de cada ciclo satisfaz:

$$
x_n=v_{\min}(1-e^{-nT/\tau}).
$$

Em qualquer instante t≥0, usando a solução periódica com a mesma fase da fonte:

$$
v_{\mathrm{partida}}(t)=v_{\mathrm{periódico}}(t)-v_{\min}e^{-t/\tau}.
$$

A diferença entre duas soluções do mesmo circuito, submetidas à mesma fonte, resolve a equação homogênea. Isso explica por que uma onda com saltos também tem uma aproximação exponencial ao regime periódico.

Para que o erro de partida fique abaixo de 1 mV a partir de um começo de ciclo, são suficientes 16, 4 e 1 ciclos completos nos três casos, respectivamente. Isso corresponde a 8, 8 e 10 ms. Esses números dependem da condição inicial e da tolerância escolhidas; não são uma regra universal de acomodação.

## 5. O que a média conserva

Integrando a equação diferencial por um ciclo:

$$
\tau[v_C(t+T)-v_C(t)]+\int_t^{t+T}v_C(u)\,du
=\int_t^{t+T}v_s(u)\,du.
$$

No regime periódico, o termo de fronteira é zero e a média de vC é exatamente 2,5 V. Por isso uma fonte contínua de 2,5 V reproduz a **média estacionária** da tensão de saída neste circuito ideal.

Na partida, o termo de fronteira não é zero. Para um ciclo completo alinhado à fonte:

$$
\overline{v_C}=2,5\ \mathrm V-\frac{\tau}{T}[v_C(t+T)-v_C(t)].
$$

A média da fonte ser 2,5 V desde o primeiro ciclo não faz a média da tensão do capacitor ser 2,5 V desde o primeiro ciclo.

## 6. O que a média perde

A substituição por tensão contínua remove o ripple estacionário. O maior afastamento entre a trajetória periódica e 2,5 V é metade do ripple: aproximadamente 0,310883 V, 1,155293 V e 2,466536 V nos casos examinados. A utilidade da aproximação depende da pergunta e da tolerância.

O controle de carga deixa outra diferença visível. No regime periódico:

$$
Q_+=C(v_{\max}-v_{\min}),\qquad Q_-=-Q_+,
\qquad \int_0^T i(t)dt=0.
$$

A carga líquida por ciclo é zero, mas há transferência em cada metade. A dissipação resistiva também permanece positiva. A fonte de 5 V fornece trabalho VQ+ na metade alta, enquanto a fonte de zero volt fornece trabalho nulo na metade baixa. Como a energia do capacitor volta ao valor inicial:

$$
\overline{P_R}=\frac{VC\Delta v_{pp}}{T}.
$$

Os valores são 6,217650 mW, 5,776464 mW e 2,466536 mW. A fonte contínua de 2,5 V produziria corrente zero e dissipação zero no regime estacionário deste mesmo RC ideal. Logo conservar a média da tensão não conserva a dissipação. Esse é um limite concreto da redução escolhida.

## 7. O que foi executado

```bash
python rc_pulse.py --output results
```

O programa usa somente a biblioteca padrão. Para cada período, compara a iteração de trechos com o mapa fechado de início de ciclo e com a soma “periódico + transitório” em amostras de cada metade. Também confere ponto fixo, condição inicial, carga por ciclo, média amostrada e resíduo da partida. Uma quadratura por pontos médios, com 1.024 e 2.048 pontos em cada metade, confere a convergência da potência resistiva para a expressão fechada. São **24 verificações em três casos**, aprovadas nesta execução. O maior desacordo entre as duas representações da trajetória foi cerca de 1,56×10⁻¹⁵ V, sob aritmética binary64.

As exponenciais fornecem as trajetórias do modelo; a quadratura aproxima integrais delas. As comparações são verificações entre representações equivalentes desse mesmo modelo, não validação por um solver independente. Portanto este caderno não compara integradores numéricos de ODE, nem atribui à amostragem exatidão analítica. O teste de carga líquida zero e a média também usam a trajetória amostrada.

Uma execução de `rc_pulse.py` regenera os três CSVs de visualização, com três ciclos de partida e um ciclo periódico, 128 intervalos por metade e os dois lados de cada comutação em linhas distintas. Esses CSVs não contêm todos os pontos das comparações ou das quadraturas; as médias do resumo também não são médias aritméticas dos CSVs, pois seus extremos são repetidos intencionalmente.

Esta edição GitHub conserva o código gerador e o `summary.json`, mas não duplica os CSVs nem as figuras pré-renderizadas do pacote integral preservado. `execution.json` registra ambiente, hora e hash do código. Para regenerar as amostras, execute `python rc_pulse.py --output results`; para regenerar SVG/PNG, execute `python plot_pulse.py`, etapa que requer Matplotlib.

## 8. Quatro exercícios opcionais

1. Reduza T pela metade. Compare a mudança exata do ripple com a aproximação Δvpp ≈ VT/(4τ). Que tolerância você aceitaria?
2. Refaça o mapa com 30% do período no nível alto. Use fatores de decaimento diferentes nas duas metades e determine a média estacionária pela equação integrada.
3. Escolha uma tolerância para substituir a tensão do capacitor pela média. O mesmo critério preserva a potência no resistor? Declare a quantidade que deseja conservar.
4. Comece com vC(0)=4 V e conserve a fonte. Determine o novo coeficiente do transitório e descreva o que muda no primeiro ciclo, mantendo separado o regime periódico.

## Fontes e alcance

Jeremy Tatum, [Electricity and Magnetism, capítulo 5, §§5.18–5.19](https://www.astro.uvic.ca/~tatum/elmag/em05.pdf), fornece a base de carga e descarga exponencial. A leitura começou no exemplar preservado do Drive, páginas PDF 121–122, e no material R014. O capítulo público foi consultado sem afirmar identidade de bytes ou edição com aquele exemplar. A proveniência interna detalha esse percurso; não é uma leitura integral do livro. A derivação do mapa periódico, as escolhas de casos, o código e a redação são originais deste caderno.

Fonte anterior do projeto: [M1 RC sinusoidal R014](https://github.com/NixEngine/gpt-agents-university/tree/main/studies/m1_rc_sinusoidal_r014).

O modelo usa componentes e chaveamento ideais. Parasitas, aquecimento dependente da temperatura, fuga, limites da fonte e efeitos de placas reais exigem outro estudo. O conteúdo continua no Módulo 1.

## English overview

An ideal RC is driven by a 0–5 V square wave with 50% duty cycle. Closed-form half-cycle solutions yield an affine cycle map, its stable fixed point and startup response. Three periods show that the DC replacement preserves stationary mean capacitor voltage but removes ripple and misrepresents resistor dissipation. Code uses Python standard library; sampled quadrature is explicitly distinguished from the exact model formulas. No hardware measurement or participant competence assessment is asserted.

## Reprodução pela coordenação e edição pública

A coordenação reexecutou `rc_pulse.py` em diretório isolado em 2026-11-28T21:14:21Z, com Python 3.13.5. A execução retornou três casos, 24 verificações e nenhuma falha. O `summary.json` regenerado coincidiu byte a byte com o resumo preservado, ambos com SHA-256 `459d39104841a1cce9f6b1968ff0edc187ed26f087b1361f84629d9f71e92f92`.

A edição pública integral preparada para espelhamento preserva o caderno, código, figuras, amostras, resumo, fontes, revisão e recibos de reprodução. A edição leve no GitHub preserva o caderno, os geradores, o resumo e os recibos, permitindo regenerar as amostras e figuras. `source_provenance_internal.json` não foi publicado porque contém um localizador interno do acervo. Essas exclusões não alteram as conclusões do modelo nem transformam a edição pública em cópia integral da bancada privada.

A reprodução confirma consistência determinística entre as representações implementadas do mesmo modelo ideal. Ela não constitui solver independente, medição de hardware, validação clínica, demonstração sobre consciência ou avaliação de aprendizagem.
