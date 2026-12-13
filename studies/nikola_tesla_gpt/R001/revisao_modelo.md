# Revisão do modelo sintético de ressonância — Tesla R001

**Conclusão:** a dimensionalidade e os balanços de energia dos dois modelos são consistentes com as hipóteses declaradas. Uma ambiguidade concreta encontrada na saída foi corrigida e a saída final foi conferida: para acoplamento nulo, a frequência do máximo agora é `null`, com estado `degenerate_flat_curve`, pois todas as frequências da grade têm a mesma potência de carga nula. As equações permaneceram consistentes; a correção evita interpretar um desempate de índice como frequência ótima.

Esta revisão examinou integralmente `modelo_ressonancia.py` e `simulacao/RESULTADOS.json`. Trata-se de exploração sintética própria motivada pelas notas históricas de Tesla, sem reconstrução de aparelho, reprodução de ensaio histórico ou teste de hardware.

## 1. Modelo fasorial

As duas malhas satisfazem V = Z₁I₁ + jωMI₂ e 0 = jωMI₁ + Z₂I₂. Eliminar I₂ produz exatamente o denominador usado no código: Z₁ + (ωM)²/Z₂. O sinal é coerente; a orientação do acoplamento determina a fase de I₂ e não altera a potência dissipada.

- L está em henries, C em farads, ω em rad/s e M = kL em henries. Assim, ωL, 1/(ωC), ωM e (ωM)²/Z₂ têm dimensão de resistência.
- V e I são fasores RMS. Portanto Pentrada = Re(VI₁*) e PR = R|I|² são as expressões corretas, sem fator adicional de 1/2.
- Os componentes resistivos são positivos e os k utilizados ficam entre 0 e 0,3. Para as indutâncias iguais, a matriz indutiva tem autovalores L(1 ± k), ambos positivos.
- O balanço Pentrada = PR₁ + PR₂ + Pcarga é o balanço médio de regime permanente do circuito idealizado. O resíduo máximo declarado, 6,11 × 10⁻¹⁶ W, caracteriza coerência numérica interna, não precisão de uma medida física.

Foi feita uma conferência independente limitada aos cinco pontos em f₀, usando a forma escalar fechada. Definindo Rs = R₂ + RL, x = (ωM)² e D = R₁Rs + x, obtém-se Pcarga = RL·V²·x/D² e η = RL·x/(Rs·D). Os resultados conferem com o JSON: erro absoluto máximo de 5,56 × 10⁻¹⁷ W na potência e 2,23 × 10⁻¹⁶ na eficiência.

O próprio circuito limita η abaixo de RL/(R₂ + RL) = 10/11 ≈ 90,91%. Maior eficiência pode acompanhar menor potência de carga sob a fonte ideal de tensão fixa; isso aparece nos resultados e não é contradição energética.

## 2. Transiente de um modo

O código define da/dt = −(γ + jΔ)a + F, com U = |a|². Consequentemente a tem unidade √J; F, √J/s; γ e Δ, s⁻¹, com radianos adimensionais. As parcelas 2Re(Fa*) e 2γU têm unidade W.

A solução a(t) = F/(γ + jΔ) · [1 − exp(−(γ + jΔ)t)] satisfaz a(0) = 0. Sua derivada é F·exp(−(γ + jΔ)t), como implementado. Multiplicar a equação por a* e somar o conjugado fornece dU/dt = 2Re(Fa*) − 2γU: a dessintonia altera a fase, sem criar uma parcela dissipativa por si mesma.

Em ressonância, U∞ = (F/γ)² = 1 µJ. As constantes de tempo de amplitude, 1/γ = 1 ms, e de decaimento livre de energia, 1/(2γ) = 0,5 ms, estão corretamente diferenciadas. O tempo informado para atingir 95% da energia ressonante é 3,676138 ms; substituição independente retorna 0,9499999999999998 da energia limite.

O balanço é instantâneo **no tempo do envelope**. Ele não corresponde a uma medição da potência instantânea da portadora eletromagnética. A normalização de a e F é uma definição do modelo; sua associação a tensão, campo ou geometria de um aparelho exigiria identificação adicional.

## 3. Correção concreta e limites de leitura dos resultados

Para k = 0, Pcarga é zero em toda a varredura. Na versão inicialmente revisada, `np.argmax` escolhia o primeiro elemento, de 70 kHz, e esse valor aparecia em `frequency_max_load_Hz`. Embora fosse um membro do conjunto de máximos empatados, apresentá-lo isoladamente sugeria uma frequência ótima identificada. O responsável pelo modelo corrigiu a saída para `frequency_max_load_Hz: null` e `maximum_status: degenerate_flat_curve`. A saída final foi verificada; os demais casos agora declaram `grid_maximum`. Nenhum ponto é promovido a ressonância de transferência na condição de acoplamento nulo.

Os demais máximos são máximos **amostrados entre 70 e 130 kHz, em passos de 25 Hz**, não soluções de otimização contínua com precisão arbitrária.

Os dois modelos são estudos distintos. O γ = 1000 s⁻¹ do envelope não foi derivado dos componentes das duas malhas. Por exemplo, a taxa de decaimento livre de amplitude da malha primária RLC isolada, R₁/(2L), seria 2500 s⁻¹ com os parâmetros usados. Não se deve, portanto, ler o transiente como a resposta temporal calibrada daquele circuito acoplado.

Permanecem fora do modelo: geometria que determine k, dependência das perdas com frequência ou temperatura, capacitâncias parasitas, radiação, descargas, corona, propagação terrestre e eficiência da eletrônica de alimentação. As verificações sustentam consistência dentro das equações adotadas; não demonstram transmissão histórica, rendimento de hardware ou hipóteses físicas externas ao modelo.

## Registro da revisão

- O responsável pelo modelo aplicou a correção de saída e acrescentou limites explícitos sobre os dois exemplos não serem calibrados entre si e sobre energia do envelope. Este revisor releu os arquivos finais e conferiu esses campos pontualmente. O programa não foi importado ou reexecutado por este revisor.
- A conferência adicional usou somente formas analíticas independentes nos pontos já declarados. Não houve ampliação da campanha de testes.

- Código final conferido, SHA-256: `4c85da9c1e225cb23ca6a7ff538ccd1592e5a127b34ff2e967e45ea616fa4b65`.
- JSON final conferido, SHA-256: `d23831b65d7aac03d1cf076ac9f374ca62fd4c099113672c18e3d10876fcacfe`.
