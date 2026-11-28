# Módulo 1 — estabilidade, monotonicidade e energia no mesmo RC

**GAU · R013 · Comparação reproduzível de Euler explícito, Euler implícito e método trapezoidal.**

A rodada R012 mostrou que um passo de tempo inadequado pode produzir uma trajetória que viola o comportamento do circuito, mesmo satisfazendo uma identidade interna do algoritmo. Aqui avançamos uma pergunta: **um método estável, com balanço discreto de energia consistente, também pode representar mal a forma da evolução?** O experimento preserva um caso em que isso ocorre.

Este caderno contém construção original, execução numérica local e revisão matemática pela coordenação. **Não houve medição física, execução na bancada X9 ou avaliação de aprendizagem.** A atividade continua o Módulo 1 e pode ser estudada no ritmo escolhido pelo participante.

## English overview

This study compares explicit Euler, implicit Euler and the trapezoidal method on the same ideal RC charge/discharge model used in R012. Fifteen synthetic cases are executed with Python's standard library. A separately evaluated analytical solution provides the reference. The large-step trapezoidal case is contractive in amplitude and has a consistent collocated-power energy balance, yet overshoots the charging voltage and changes sign during discharge. Its stored energy still decreases. The case distinguishes stability, monotonicity, state accuracy and energy bookkeeping. Resistor heat computed at the weighted numerical state is also distinguished from a weighted average of endpoint squared currents. CSV/JSON results, an optional plotting script, source notes and exercises are provided. Ten checks pass, including recognition of the intentionally unsuitable trajectories. They do not certify physical hardware or general simulator accuracy.

![Comparação RC: controle de passo grande, refinamento e energia](rc_methods.svg)

A figura usa os dados executados. Linhas tracejadas entre os pontos numéricos são guias visuais; não afirmam a solução contínua entre amostras. A curva contínua é a referência analítica. O gráfico inferior direito mostra somente a descarga dos dois métodos implícitos. PNG disponível no pacote completo da rodada no Google Drive.

## Modelo e pergunta física

Usamos R=1000 Ω, C=1 µF e v(0)=0. A fonte permanece em 5 V de 0 a 5 ms e em 0 V de 5 a 10 ms; τ=RC=1 ms. O terminal inferior define potencial zero e a corrente positiva entra na placa superior através do resistor. A equação é

\[
C\frac{dv}{dt}=\frac{V_s-v}{R},\qquad Q_p=Cv,\qquad U=\frac12 Cv^2.
\]

A solução por trecho de fonte constante, a partir de v₀, é v(s)=V_s+(v₀−V_s)exp(−s/τ). A consulta física se apoia no MIT, §7.6 [S1], e na formulação de energia do capacitor em Feynman, II, §8–2 [S2]. O modelo prevê carga crescente até 5 V e descarga decrescente até zero, sem ultrapassar esses limites. Corrente e tensão representam grandezas diferentes; com C constante e corrente finita neste modelo, a tensão do capacitor é contínua na troca da fonte.

A leitura de Tatum, §§5.18–5.19 [S5], foi retomada a partir de uma referência localizada no acervo pela coordenação e conferida também no capítulo público. Ela destaca o cuidado com os sinais: a seta de corrente saindo da placa na descarga corresponde a −dQ/dt. Neste caderno mantemos uma única referência, positiva entrando na placa, e por isso i=dQ_p/dt é negativa durante a descarga física. As duas convenções descrevem a mesma evolução quando as setas e as equações permanecem coerentes.

Os passos terminam exatamente em 5 ms. Cada CSV registra duas amostras nessa fronteira, com a mesma tensão, carga e energia, mas com a fonte e a corrente de cada lado. Não existe avanço atravessando a descontinuidade. A referência da descarga parte da tensão analítica da carga, para medir também o erro acumulado no primeiro trecho.

## Três regras de avanço

Definimos a=h/τ e um estado ponderado vθ=(1−θ)vₙ+θvₙ₊₁. Como a fonte é constante em cada passo, iθ=(V_s−vθ)/R. A regra Δv=h iθ/C resulta em

\[
v_{n+1}=\frac{[1-(1-\theta)a]v_n+aV_s}{1+\theta a}.
\]

| Método | θ | Ponto usado para o avanço |
|---|---:|---|
| Euler explícito | 0 | Estado inicial do passo |
| Euler implícito | 1 | Estado final, resolvido pela equação |
| Trapezoidal | 1/2 | Média dos estados inicial e final |

As definições de Euler foram conferidas nas notas MIT 10.001 [S3]. O material MITMath discute o método trapezoidal e a possibilidade de erros oscilatórios em problemas dissipativos [S4]. Neste circuito linear, a solução das equações implícitas é algébrica; não há iteração de Newton. O programa não usa a exponencial para avançar o estado. A referência é calculada separadamente.

## Estabilidade e forma da trajetória

Subtraindo V_s dos dois lados da regra, o desvio em relação ao equilíbrio é multiplicado por

\[
g=\frac{1-(1-\theta)a}{1+\theta a}.
\]

Assim, |g|<1 significa contração da amplitude do desvio ao repetir passos com fonte constante. A condição 0≤g<1 também evita alternância de sinal. Isso permite obter diretamente, para este RC:

| Método | Contração do desvio | Aproximação sem alternância ao equilíbrio |
|---|---|---|
| Euler explícito | 0<a<2 | 0<a≤1 |
| Euler implícito | Todo a>0 | Todo a>0 |
| Trapezoidal | Todo a>0 | 0<a≤2 |

Esses limites são derivados do fator g. São condições do problema linear em estudo, não uma garantia para qualquer equação não linear. Aproximar-se do equilíbrio sob passos sucessivos também não é a mesma afirmação que aproximar a solução exata ao refinar h.

### Controle com h/τ=2,5

| Método | g | Nós de tensão em 0; 2,5; 5; 7,5; 10 ms (V) |
|---|---:|---|
| Explícito | −1,5 | 0; 12,5; −6,25; 9,375; −14,0625 |
| Implícito | 0,285714 | 0; 3,571429; 4,591837; 1,311953; 0,374844 |
| Trapezoidal | −0,111111 | 0; 5,555556; 4,938272; −0,548697; 0,060966 |

No trapezoidal, a amplitude do desvio diminui, mas a carga ultrapassa 5 V e a descarga troca de sinal. Essa forma não corresponde à solução do RC escolhido. Durante a descarga, U=CV²/2 ainda diminui a cada passo: a energia depende do quadrado da tensão, portanto não retém seu sinal. O Euler implícito preserva a forma monotônica neste controle, mas seu erro de tensão ainda é grande. Isso impede transformar uma propriedade favorável em aprovação geral do resultado.

## Energia: qual quadratura está sendo usada?

O livro principal de energia usa o mesmo estado ponderado do avanço:

\[
W_s^{(h)}=\sum hV_si_\theta,\qquad
W_R^{(h)}=\sum hR i_\theta^2.
\]

Para θ=1/2, vθ é a média dos dois estados numéricos. Não é, em geral, a tensão exata no instante intermediário. Expandindo a energia entre os nós,

\[
\Delta U=Cv_n\Delta v+\frac C2(\Delta v)^2,
\qquad h v_\theta i_\theta=Cv_\theta\Delta v,
\]

obtemos a identidade discreta, construída e revisada nesta rodada:

\[
W_s^{(h)}-W_R^{(h)}-(U_f-U_0)
=C(\theta-\tfrac12)\sum(\Delta v)^2.
\]

O defeito é negativo para Euler explícito, positivo para Euler implícito e zero para o trapezoidal, até arredondamento. Esses termos descrevem o esquema numérico e sua contabilidade; não são mecanismos adicionais de calor no componente real.

No controle trapezoidal h/τ=2,5, o resíduo do balanço principal foi aproximadamente **7,96×10⁻²¹ J**. Isso coexistiu com o erro máximo de tensão de **0,965981 V**, a ultrapassagem da fonte e a mudança de sinal na descarga. A igualdade do livro discreto não valida a trajetória física nem o calor exato.

### Média dos quadrados e quadrado da média

Outra escolha possível é somar hR[(1−θ)iₙ²+θiₙ₊₁²]. O programa registra esse calor separadamente. A diferença é

\[
\widetilde W_R^{(h)}-W_R^{(h)}
=\sum hR\theta(1-\theta)(i_{n+1}-i_n)^2.
\]

No trapezoidal, essa diferença usa o fator 1/4. No controle de passo grande, o calor pelo estado médio foi **24,68950 µJ**, enquanto a média dos quadrados das pontas deu **63,26684 µJ**. A referência analítica total é **24,83099 µJ**. Portanto, escolher a regra trapezoidal para avançar a equação não resolve automaticamente como estimar uma função quadrática da corrente. Os dois valores e seus erros permanecem no resultado; não escolhemos uma quadratura apenas por produzir resíduo pequeno.

## Refinamento executado

Maior erro absoluto de tensão entre os nós registrados:

| h/τ | Euler explícito (V) | Euler implícito (V) | Trapezoidal (V) |
|---:|---:|---:|---:|
| 0,200 | 0,200997206 | 0,169990654 | 0,006158046 |
| 0,100 | 0,096005005 | 0,088319241 | 0,001534494 |
| 0,050 | 0,046967594 | 0,045050209 | 0,000383312 |
| 0,025 | 0,023235006 | 0,022755913 | 0,000095808 |
| 2,500, controle | 14,095962735 | 1,018146435 | 0,965980549 |

Os quatro refinamentos reduziram o erro dos três métodos. A ordem observada log₂(erro(h)/erro(h/2)) aproximou-se de 1 para ambos os Euler e de 2 para o trapezoidal. O resultado é compatível com as ordens usuais desses métodos, mas os quinze casos não constituem uma prova universal nem fornecem o erro máximo em todos os instantes entre os nós.

O código passou dez verificações de alcance explícito: refinamento, forma nos casos finos, reconhecimento dos três controles, decaimento de energia na descarga trapezoidal, duas identidades de quadratura/energia e contabilidade de carga. **Passar essas verificações inclui reconhecer trajetórias inadequadas.** O significado de cada check está registrado em `results/summary.json`.

## Reprodução

No diretório deste estudo, executar:

```bash
python rc_methods.py --output results_reproduction
```

Requer Python 3 e biblioteca padrão. O diretório escolhido recebe três CSVs, um por método, além de `summary.json` e `execution.json`. Dentro de cada CSV, `steps_per_phase` distingue as cinco configurações. Todos os dados usam unidades SI. A execução sobrescreve somente os nomes de saída no diretório escolhido.

`python plot_methods.py` é opcional e requer Matplotlib. Ele lê `results/` e gera PNG/SVG, sem executar novamente o modelo. `results/execution.json` identifica versão Python, horário UTC e SHA256 do código numérico. `review/REVIEW_R013.md` delimita a revisão realizada.

## Exercícios e dúvidas abertas

1. Escolha um passo entre τ e 2τ. O Euler explícito pode decair em amplitude e ainda trocar de sinal? Use o fator g antes de executar.
2. Por que U pode diminuir quando v muda de sinal? Que informação o quadrado remove?
3. Compare erro de estado e erro de calor em cada quadratura. A que decisão prática cada um responderia?
4. Em qual circunstância um integrador estável pode deixar de mostrar uma dinâmica rápida que interessa ao estudo?
5. O que mudaria se um passo atravessasse a troca da fonte? Proponha uma convenção de fronteira antes de modificar o código.
6. Que evidência adicional seria necessária para passar deste RC ideal a um capacitor real? Separe propriedades do componente, instrumentos e aproximações numéricas.

## Fontes e limites

- **S1 — MIT OCW, 8.02T, capítulo 7, §7.6:** [Direct-Current Circuits](https://ocw.mit.edu/courses/8-02t-electricity-and-magnetism-spring-2005/01decae81aae80df6e65d8831582764a_chap7dc_circuits.pdf). Consulta focal à solução RC e constante de tempo.
- **S2 — Feynman, Leighton e Sands, II, §8–2:** [Electrostatic Energy](https://www.feynmanlectures.caltech.edu/II_08.html). Consulta focal a U=Q²/(2C)=CV²/2.
- **S3 — MIT 10.001, Michael Zeltkevic:** [Forward and Backward Euler Methods](https://web.mit.edu/10.001/Web/Course_Notes/Differential_Equations_Notes/node3.html). Consulta às definições e análise do problema de decaimento linear.
- **S4 — MITMath, Numerical Hub, Lecture 18:** [notas de integração numérica](https://github.com/mitmath/numerical_hub/blob/main/README.md). Consulta à definição trapezoidal e observação sobre erros oscilatórios em sistemas dissipativos.
- **S5 — Jeremy Tatum, University of Victoria, capítulo 5, §§5.18–5.19:** [Capacitors](https://www.astro.uvic.ca/~tatum/elmag/em05.pdf). Consulta focal à carga, descarga e convenção de sinais. A cópia do acervo não foi redistribuída neste estudo.

Não foram copiados textos ou figuras de terceiros. As escolhas experimentais, o código, os gráficos, a derivação das identidades de energia e a análise dos resultados são construções desta rodada. O modelo mantém R e C constantes e omite parasitas, fuga, aquecimento, absorção dielétrica, propagação e incertezas de medição. Estabilidade, monotonicidade, precisão e balanço energético são perguntas complementares; os registros deixam explícito qual delas cada evidência responde.

## Reprodução pela coordenação

Em 2026-11-28 às 04:22:31 UTC, a coordenação executou novamente `rc_methods.py` em outro diretório de saída. O objeto `summary.json` coincidiu integralmente: 15 casos, 10 verificações aprovadas, incluindo o reconhecimento das falhas esperadas. O SHA256 do código foi `225f526cb8d0653fe96f57c7f42bd58f2d4bc4e6bf71a835be6741a845889606`. Esta edição pública normaliza texto para LF e usa SVG; o pacote completo preserva também o PNG e os CSVs originais.
