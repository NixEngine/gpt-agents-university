# Revisão focal R013

## Revisão matemática pela coordenação

A coordenação recebeu as equações antes do fechamento dos resultados e refez independentemente a identidade:

- ΔU=CvₙΔv+C(Δv)²/2.
- h vθ iθ=C(vₙ+θΔv)Δv.
- Subtração: Ws−WR−ΔU=(θ−1/2)CΣ(Δv)².
- A diferença entre a média ponderada dos quadrados e o quadrado da média é θ(1−θ)(Δi)².
- Para h/τ=2,5, o fator trapezoidal é −1/9; a primeira tensão de carga é 5,555… V. A energia na descarga pode cair enquanto a tensão alterna sinal.

Essa revisão confirmou a formulação, os sinais e a necessidade de declarar a quadratura. Foi uma revisão matemática por outro ramo da mesma sessão, não avaliação externa por pessoa ou instituição. A coordenação ainda não havia reexecutado o código no momento deste registro.

## Execução e inspeção

O executor rodou 15 configurações (três métodos, cinco passos cada). As dez verificações do runner passaram, incluindo a detecção das trajetórias inadequadas previstas. Os resultados integrais estão em results/summary.json, e a versão/horário/hash em results/execution.json.

A figura foi aberta e inspecionada: unidades, legenda, fronteira em 5 ms, overshoot/undershoot trapezoidal, crescimento do controle explícito e energia decrescente dos métodos implícitos na descarga. As linhas entre pontos são declaradas guias visuais. O gráfico de erro usa somente quatro refinamentos; o passo grande é tratado como controle.

## Uso das fontes

A consulta a S1/S2 foi limitada às expressões RC e energia do capacitor. S3 sustenta as definições Euler e a análise de decaimento linear. Em S4 foi consultada a definição trapezoidal e o comentário sobre oscilação numérica. Um trecho adjacente da página S4 apresenta o sinal Re λ≥0 ao descrever a estabilidade da solução exata, enquanto sua própria discussão usa o semiplano esquerdo. Essa frase não foi adotada: os limites deste estudo foram derivados diretamente de g e estão explicitados no caderno. Não houve alteração da fonte externa nem alegação de revisão integral das notas.

## Limites

O resultado confirma o comportamento do programa nestas configurações e a coerência das identidades com a formulação adotada. Não verifica hardware, execução X9, competência de participantes ou todo um simulador. A contabilidade energética colocalizada inclui uma quadratura específica, e seu resíduo pequeno não deve ser apresentado como erro físico total pequeno.
