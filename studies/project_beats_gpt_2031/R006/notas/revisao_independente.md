# R006 — Revisão independente dos estudos W011–W015

## Resultado e escopo

**Os 70 cenários foram conferidos sem divergência numérica ou dimensional material dentro das hipóteses declaradas.** A revisão identificou 740 comparações de campos, com diferença numérica absoluta máxima de `7 × 10⁻¹³` entre os CSVs e o recálculo independente. A tolerância usada para arredondamento foi `10⁻⁹` nas respectivas unidades. Os casos desfavoráveis permanecem nos dados.

Foram lidos integralmente `estudo_membros_bateria.py`, `configuracao.json`, os seis CSVs e `verificacao_algebrica.json`. O recálculo usou aritmética decimal de 50 dígitos, sem importar ou executar funções do código do autor. Em W011, a corrente foi recalculada por módulo idêntico usando a fórmula quadrática direta, em vez de reaproveitar a função numericamente racionalizada do autor ou depender do circuito equivalente do pack. Todos os arquivos revisados tiveram SHA-256 registrado antes do recálculo e permaneceram inalterados.

O registro completo está em `modelo/verificacao_independente.json`, incluindo hashes, métodos, contagem dos casos negativos e valores recalculados dos 70 cenários. Esta revisão avalia consistência algébrica e interpretação dos resultados atuais; não qualifica células, conversores, capacitores, troca de módulos, comportamento no frio ou autonomia de uma missão.

| Estudo | Cenários | Resultado da conferência |
|---|---:|---|
| W011 — topologias | 20 | Correntes, quedas de tensão, perdas, energia presente/conectada e interrupções coerentes |
| W012 — orçamento de volume | 27 | Energia calculada e ganhos positivos, nulos e negativos preservados |
| W013 — caminho iônico idealizado | 3 | Resistência, queda de tensão, perdas e razões corretas |
| W014 — inércia geométrica | 2 | `I = m r²` e razão 9 corretas |
| W015 — reserva da pelve | 9 | Energia disponível, demanda, margem e caso insuficiente corretos |
| W015 — ponte capacitiva | 9 | Conversão de ms, energia e capacitância ideal corretas |

## W011 — topologias, remoção e perdas

Cada módulo hipotético possui 24 V em circuito aberto, 20 Ah, resistência interna de 0,020 Ω e limite assumido de 20 A. A energia nominal presente em cada módulo é `24 V × 20 Ah = 480 Wh`; dois módulos somam 960 Wh. Conectar em série ou paralelo redistribui tensão e capacidade em Ah, mantendo essa energia nominal dos mesmos dois módulos.

O balanço utilizado é:

\[
P_{\mathrm{terminal}}=(V_{oc}-IR)I,
\qquad
P_{\mathrm{fonte}}=V_{oc}I,
\qquad
P_{\mathrm{interno}}=I^2R.
\]

No recálculo por módulo, a raiz de menor corrente foi obtida por

\[
I=\frac{V_{oc}-\sqrt{V_{oc}^{2}-4R P_{\mathrm{terminal,módulo}}}}{2R}.
\]

Para módulos idênticos e divisão equilibrada, a soma das potências dos módulos reproduz os CSVs. Os resultados representativos são:

| Arranjo e disponibilidade | Corrente em cada módulo (A) | Aquecimento interno total (W) | Potência total da fonte ideal (W) |
|---|---:|---:|---:|
| Série direta, dois módulos | 8,392022 | 2,817041 | 402,817041 |
| Série regulada, dois módulos | 8,858152 | 3,138674 | 425,191306 |
| Paralelo com conversor comum, dois módulos | 8,858152 | 3,138674 | 425,191306 |
| Conversores independentes, dois módulos | 8,879298 | 3,153677 | 426,206309 |
| Um módulo com caminho/conversor admitido | 17,851077 | 6,373219 | 428,425851 |

A série direta fornece aproximadamente **47,664319 V** sob a carga de 400 W. O arquivo não a apresenta como uma fonte regulada de 48 V. A faixa admitida de 44–52 V é uma hipótese explícita.

Com dois módulos em paralelo, a corrente física total é 17,716304 A, enquanto cada módulo conduz 8,858152 A. As perdas internas são somadas como `2 × 0,020 Ω × (8,858152 A)²`, e não calculadas atribuindo a corrente total a cada módulo. Por isso, série regulada e paralelo regulado têm o mesmo aquecimento interno sob a eficiência e o consumo auxiliar iguais assumidos. Esse resultado não compara perdas reais de cabos, conectores ou conversores, que não foram modeladas.

Dois conversores independentes acrescentam 1 W de consumo auxiliar de entrada em relação ao conversor comum. A fonte ideal passa a fornecer aproximadamente **1,015003 W** a mais: 1 W adicional no consumo auxiliar e cerca de 0,015003 W de aumento das perdas internas provocado pela corrente um pouco maior. Essa diferença está corretamente contabilizada.

### Remoção e casos negativos

- As topologias de série direta e série regulada sem bypass ficam abertas quando apenas um módulo permanece. Os quatro casos de remoção unilateral mantêm 480 Wh nominalmente presentes, mas registram zero energia conectada, inviabilidade e duração vazia.
- O comparador de série com bypass admite explicitamente um caminho de bypass e um conversor capaz de operar com um módulo. A manutenção da alimentação nesse comparador é condicional à hipótese, não atribuída à série comum.
- As cinco topologias com nenhum módulo disponível permanecem desconectadas. São nove linhas desconectadas ao todo.
- As durações em horas são razões entre energia nominal e potência de fonte ideal sob parâmetros constantes. O campo `duration_is_mission_autonomy` permanece falso em todas as linhas.

W011 é um comparador de duas baterias. A reserva adicional da pelve é tratada separadamente em W015. Não há, nestes dados, simulação dinâmica integrada das três baterias ou da comutação durante a troca.

## W012–W014 — volume, transporte iônico e distribuição de massa

### W012

A fórmula `E = 2 × max(0, V_envelope × fração − V_serviços) × densidade` é dimensionalmente consistente: litros multiplicados por Wh/L produzem Wh. A densidade de 250 Wh/L refere-se à parcela de armazenamento e é uma hipótese comum aos comparadores; não foi interpretada como desempenho comercial de bateria estrutural.

Dos 27 cenários, **8 apresentam ganho, 3 igualdade e 16 perda** frente à referência. Um exemplo útil é envelope de 3 L por lado, ocupação inicial de 70% e 0,50 L extra por lado para serviços: a energia do par cai de 825 Wh na referência para 800 Wh, ganho de **−25 Wh ou −3,0303%**. A ocupação inicial maior não apaga o custo dos serviços. Nenhum caso negativo foi removido.

### W013

Com condutividade hipotética de 1 S/m, área fixa de 0,1 m² e corrente imposta de 10 A, `R = L/(κA)` fornece:

| Comprimento | Resistência | Queda exigida a 10 A | Perda a 10 A |
|---|---:|---:|---:|
| 25 µm | 0,00025 Ω | 0,0025 V | 0,025 W |
| 1 mm | 0,010 Ω | 0,100 V | 1 W |
| 0,5 m | 5 Ω | 50 V | 500 W |

A razão de resistência entre 0,5 m e 25 µm é 20.000. Os 50 V e 500 W são consequências de impor 10 A ao volume ôhmico hipotético. Não afirmam que uma bateria comum sustente esse ponto, nem representam todas as arquiteturas de bateria de fluxo ou de armazenamento distribuído.

### W014

Uma massa pontual de 2 kg a 0,2 m do mesmo eixo tem inércia de 0,08 kg·m²; a 0,6 m, 0,72 kg·m². A razão é 9, pois o raio triplicou e a dependência é quadrática. Não foi calculado consumo de marcha, torque articular ou trajetória do centro de massa. A razão 9 não deve ser apresentada como multiplicador da energia de locomoção.

## W015 — contas prioritárias

### Reserva de 100 Wh

Para fração utilizável de 80% e eficiência de 95%:

\[
E_{\mathrm{barramento}}=100\,\mathrm{Wh}\times0{,}80\times0{,}95
=\mathbf{76\,\mathrm{Wh}}.
\]

As duas frações são adimensionais. O cálculo aplica a fração utilizável à energia nominal e a eficiência à conversão dessa energia. Outros consumos/perdas devem estar na demanda assumida ou ser acrescentados quando definidos.

### 600 W por 10 minutos

\[
E_{\mathrm{demanda}}=600\,\mathrm{W}\times\frac{10}{60}\,\mathrm{h}
=\mathbf{100\,\mathrm{Wh}}.
\]

Com as mesmas frações, a energia nominal mínima pelo critério energético é:

\[
E_{\mathrm{nominal,mín}}=\frac{100}{0{,}80\times0{,}95}
=\mathbf{131{,}578947\,\mathrm{Wh}}.
\]

A referência de 100 Wh não basta: tem margem de **−24 Wh no barramento** e duração energética de **7,6 minutos** a 600 W. Esse é o caso insuficiente preservado entre os nove cenários. Os outros oito passam somente no critério energético.

Uma bateria com 131,58 Wh nominais não está automaticamente qualificada para fornecer 600 W. A potência instantânea, corrente, tensão sob carga, C-rate e desempenho no frio não decorrem desse valor de energia. O CSV preserva `instantaneous_power_qualification = not_established` em todos os casos e não afirma transferência sem interrupção.

### 300 W durante 10 ms, com 48 → 44 V

O intervalo é `10 ms = 0,010 s`, portanto:

\[
E=P\Delta t=300\times0{,}010=\mathbf{3\,J}.
\]

Usando apenas a energia de um capacitor ideal:

\[
\tfrac12 C(48^2-44^2)=3,
\qquad
C=\frac{6}{368}=\mathbf{0{,}016304348\,F}
=\mathbf{16{,}304348\,mF}.
\]

A unidade resulta de `J/V² = F`. A corrente da carga de potência constante cresce de **6,25 A** a 48 V para **6,818182 A** a 44 V. O cálculo não confunde milissegundos com segundos nem farads com milifarads.

Essa capacitância é um mínimo energético ideal para o intervalo e a queda de tensão escolhidos. ESR, ESL, fuga, envelhecimento, tolerância, corrente de conexão e limites da eletrônica estão explicitamente fora do modelo. Logo, o resultado não seleciona um componente nem demonstra continuidade de alimentação em hardware.

## Parecer

Não foi necessário solicitar correção ao autor. Fórmulas, unidades, topologias de remoção, perdas internas e critérios de energia dos 70 cenários são consistentes com a configuração. A redação do relatório principal deve preservar as qualificações acima, especialmente a separação entre energia e potência, entre reserva e comutação, e entre exemplos algébricos e comportamento de componentes reais.
