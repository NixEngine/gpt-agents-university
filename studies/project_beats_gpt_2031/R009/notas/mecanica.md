# R009 — Distribuição de massa, dinâmica articulada e limites de equilíbrio

**Estado:** modelo numérico executado, com 3.888 combinações e 9.612 amostras nominais completas. Não foi executado ensaio com robô físico. O modelo calcula uma contribuição de trabalho dos membros em movimento prescrito e apoiado; não demonstra marcha estável e não estima a potência total para caminhar.

## 1. Comparações controladas

| Variante | Referência energética e posição | Computação | Massa nominal |
|---|---|---|---:|
| `BASE_CALVES` | 2 × 350 Wh nas coxas; 80 Wh na pelve; cápsula de 20 Wh; 2 × 100 Wh nas panturrilhas: 1.000 Wh | Dois computadores centrais, 1,8 kg no total | 46,8 kg |
| `BICEPS_REPLACE` | Desloca os 200 Wh das panturrilhas para os bíceps; mantém 1.000 Wh | Os mesmos computadores passam para os bíceps | 46,8 kg |
| `BICEPS_ADD` | Preserva os 200 Wh das panturrilhas e acrescenta 200 Wh nos bíceps: 1.200 Wh | Os mesmos computadores passam para os bíceps | 47,8 kg |

Substituição significa deslocar os módulos de reserva, preservando a estrutura mecânica das panturrilhas. Não há remoção de segmentos do corpo. A referência possui os mesmos dois computadores das outras variantes para separar o efeito da posição do efeito da quantidade de processamento.

O ponto nominal adota **200 Wh/kg por pack**, incluindo uma hipótese agregada de embalagem, e 40 kg de corpo vazio. Isso é uma escolha de modelo, não uma especificação de produto. Os 200 Wh deslocados pesam 1 kg; a computação pesa 1,8 kg. A massa do auxiliar emergencial está incluída nesse orçamento agregado, sem BOM físico validado. Cabos, suportes e refrigeração adicionais específicos da montagem ainda precisam ser pesados; mantê-los iguais favorece uma comparação controlada, mas pode subestimar a penalidade real de distribuir módulos.

## 2. Geometria e movimento

O corpo vazio contém torso/cabeça de 18 kg, pelve de 6 kg, duas coxas de 4,5 kg, duas pernas inferiores de 2 kg e dois braços superiores efetivos de 1,5 kg. Quadril e ombro estão a 0,90 e 1,42 m. Coxa e perna inferior têm 0,42 m cada; braço superior, 0,30 m. A computação central fica a 1,30 m. Pés, antebraços, atuadores e carenagem não têm geometrias independentes neste modelo reduzido.

As massas estruturais móveis têm inércia intrínseca de barra uniforme, `I = m L²/12`. Baterias e computadores são massas pontuais. A massa da bateria principal de cada coxa é `350 Wh / densidade do pack`. No caso nominal, o módulo da panturrilha fica 0,22 m abaixo do joelho e o módulo do bíceps 0,15 m abaixo do ombro.

As articulações seguem trajetórias senoidais analíticas. A fase dos lados difere em π. O quadril oscila ±0,35 rad; o joelho tem média −0,35 rad, amplitude 0,30 rad e defasagem de 0,60 rad. O braço solto oscila ±0,35 rad. O braço recolhido fica em média a 0,20 rad, com oscilação de apenas ±0,05 rad, mais próximo do torso. A frequência declarada é em passos por minuto, com **dois passos por ciclo**, portanto `T = 120/cadência` segundos.

Quadris e ombros permanecem fixos no espaço. Não há translação do corpo, impacto, contato dos pés, oscilação do torso ou solução de forças de apoio. A geometria é adequada à comparação de massas em uma bancada de movimento; não corresponde a uma trajetória de caminhada já realizável em equilíbrio.

## 3. Trabalho calculado, em vez de inferido apenas da inércia

Para uma massa na perna inferior, a cinemática articulada usa:

\[
x=L\sin q_h+r\sin(q_h+q_k),\quad
z=z_h-L\cos q_h-r\cos(q_h+q_k).
\]

Velocidades, acelerações e Jacobianos são analíticos. A demanda de torque é obtida por `τ = Jᵀ m(a − g)` e acrescida dos termos das inércias intrínsecas. Esse procedimento é uma aplicação de dinâmica inversa para trajetórias prescritas; a formulação de sistemas multicorpos e o papel do contato estão descritos nas notas do MIT [1–3].

Em cada articulação, calcula-se `P = τ q̇`. Integram-se separadamente as parcelas positivas e negativas: `W+` e `W−`, ambas em joules. Uma aproximação de energia elétrica da contribuição calculada é:

\[
E_{\rm eixos}=\frac{W^+/\eta_d-\eta_r W^-}{3600}\ {\rm Wh},\qquad
P_{\rm eixos}=\frac{W^+/\eta_d-\eta_r W^-}{T}\ {\rm W}.
\]

Usa-se eficiência de acionamento de 85% e regeneração de 0%, 40% ou 70%. São sensibilidades, não rendimentos medidos. Torque tem unidade N·m; multiplicar por velocidade angular em rad/s produz J/s. A divisão por 3.600 converte joules em Wh. A energia negativa é recuperada apenas pela fração de regeneração adotada.

O mecanismo ideal e periódico retorna à energia inicial: o trabalho assinado fecha próximo de zero. O consumo elétrico positivo resulta das perdas de conversão supostas. Não foram incluídos atrito, perdas no cobre, eletrônica em espera, bombeamento, perdas de manutenção de postura, limites do inversor ou compartilhamento instantâneo de energia entre eixos.

**Consequência:** os valores de poucos watts abaixo não são potência de marcha. Não se deve dividir a capacidade do pack por esses watts para anunciar autonomia locomotora. Para isso faltam contato, progressão, dinâmica de corpo livre e medições das perdas reais.

## 4. Resultado nominal

Condições: 200 Wh/kg; computação 1,2 kg à direita e 0,6 kg à esquerda; 90 passos/min; regeneração 40%; demais parâmetros nominais.

| Variante | Braços | Massa (kg) | Altura COM (m) | Pico no ombro (N·m) | Contribuição dos eixos (W) |
|---|---|---:|---:|---:|---:|
| Referência | Soltos | 46,8 | 0,9433 | 0,407 | 2,703 |
| Substituição | Soltos | 46,8 | 0,9637 | 0,967 | 2,368 |
| Adição | Soltos | 47,8 | 0,9490 | 0,967 | 2,894 |
| Referência | Recolhidos | 46,8 | 0,9435 | 0,496 | 2,585 |
| Substituição | Recolhidos | 46,8 | 0,9641 | 1,072 | 2,107 |
| Adição | Recolhidos | 47,8 | 0,9493 | 1,072 | 2,633 |

Com braços soltos, substituir reduz a contribuição calculada em 12,39%, enquanto adicionar a aumenta em 7,07%. O pico de torque de quadril cai de 3,490 para 2,488 N·m na substituição, e o do joelho de 2,472 para 1,983 N·m. A carga antes suportada pelos membros inferiores passa a exigir mais dos ombros.

Recolher os braços reduz a excursão, mas aumenta o torque gravitacional da postura média escolhida. No nominal da substituição, o pico do ombro sobe de 0,967 a 1,072 N·m enquanto o trabalho diminui. Isso mostra por que trabalho mecânico pequeno não garante pouca corrente: sustentar torque em motor parado pode consumir energia sem trabalho externo. Essa perda ainda não está no modelo.

A inércia devida aos packs das panturrilhas em relação ao quadril é 0,4096 kg·m² no nominal. A inércia das cargas dos braços em relação ao ombro é 0,063 kg·m² na substituição e adição. **São eixos diferentes:** esses números não devem ser subtraídos como uma única inércia nem convertidos diretamente em economia elétrica. O trabalho acima usa as articulações e os termos gravitacionais explicitamente.

## 5. Centro de massa, simetria e equilíbrio

Para uma triagem estática, adota-se um retângulo de apoio com meios comprimentos 0,12 m na direção frontal e 0,17 m na lateral. O centro de massa é `Σ m r / Σ m`. Sob terreno plano, altura constante, atrito suficiente e taxa de momento angular desprezível, o limite geométrico de aceleração é `a ≈ g d/h`, onde `d` é a margem até a borda e `h` a altura do centro de massa. É uma aproximação derivada do critério de centro de pressão [3], não a aceleração recuperável real de um robô nem uma medida de risco de queda.

A substituição eleva o COM nominal em **20,4 mm**. A adição eleva em **5,7 mm** frente à referência, porque preserva as massas inferiores. Elevar o COM reduz a aceleração admissível nessa aproximação quando a margem de apoio é a mesma. No caso assimétrico e de braços soltos, o limite lateral passa de 1,767 m/s² na referência a 1,697 m/s² na substituição, redução de cerca de 3,97%. A adição fica em 1,724 m/s².

Com 1,2 kg de computação à direita e 0,6 kg à esquerda, o COM desloca-se aproximadamente 3,21 mm para a direita na substituição. Com 0,9 kg em cada lado, o deslocamento lateral desaparece por simetria. Recolher os braços diminui o braço de alavanca lateral, mas não elimina a elevação do COM. Os três casos mantêm projeção estática dentro do retângulo hipotético; isso não demonstra estabilidade dinâmica, contato suficiente ou resistência a perturbações.

## 6. Varredura e verificação

A grade contém 3 variantes × 2 posturas × 2 distribuições de computação × 3 densidades do pack × 3 massas de computação × 3 posições na panturrilha × 3 posições no bíceps × 4 cadências = **3.888 cenários**. Densidades: 150/200/250 Wh/kg; massa computacional total: 0,9/1,8/2,7 kg; distâncias da panturrilha: 0,10/0,22/0,34 m; distâncias do bíceps: 0,08/0,15/0,23 m; cadências: 60/90/120/150 passos/min.

Há 1.296 comparações pareadas por variante contra a referência de mesmas condições. Na substituição, a variação da contribuição mecânica vai de **−34,74% a +4,81%**; na adição, de **−0,68% a +12,63%**. Portanto, a vantagem não é universal. Cadência e distribuição espacial alteram a relação de fase entre gravidade e aceleração; em alguns casos adicionar massa pode reduzir trabalho em certos eixos por aproximação de uma resposta pendular. Isso não implica energia gratuita nem benefício total de marcha. Contagens da grade não são probabilidades de operação real.

As verificações executadas conferem conservação de massa, solução independente de pêndulo simples, fechamento da energia no ciclo e convergência ao aumentar de 801 para 1.601 amostras nos 12 casos nominais. O maior resíduo de identidade energética em toda a grade é 5,33 × 10⁻¹⁵ J. Os erros relativos de integração de trabalho nos nominais ficaram abaixo de 0,02%. Essas verificações confirmam aritmética, unidades e resolução; não validam a adequação física do corpo proposto.

## 7. Próximos ensaios físicos necessários

1. Pesar módulos completos, incluindo BMS, interfaces térmicas, suportes, cabos e conectores; obter COM e tensor de inércia de cada módulo por CAD e identificação experimental.
2. Executar trajetórias apoiadas com sensores de torque, encoders, corrente e tensão sincronizados; medir trabalho positivo, negativo e energia efetivamente devolvida ao barramento. Comparar braços soltos e recolhidos incluindo o gasto para sustentar postura.
3. Verificar limites de carga, frenagem, fixação e pressão de contato dos suportes dos bíceps e das panturrilhas; comparar montagens simétricas e assimétricas com a mesma massa total.
4. Passar a um modelo de corpo livre com pés e contatos, atrito, momentos de contato, saturações e impactos. Só então testar marcha apoiada por dispositivo de segurança, medir forças no solo e resposta a perturbações.
5. Medir o consumo completo durante progressão real, velocidades e terrenos definidos, incluindo computação e controle térmico. Confrontar autonomia com capacidade útil e condições de temperatura, não apenas com capacidade nominal.

## 8. Reprodução e fontes

Executar a partir da raiz que contém `GPT2031_R009`:

```bash
python GPT2031_R009/mecanica/modelo_mecanico.py
python GPT2031_R009/mecanica/analisar_comparacoes.py
```

O primeiro script gera configuração, CSVs, verificação e gráfico de comparação. O segundo reproduz os pares de cenários e o esquema das posições. Dependências observadas: Python 3, NumPy 2.3.5 e Matplotlib 3.10.8. Os arquivos CSV preservam parâmetros e resultados, sem selecionar apenas os casos favoráveis.

Fontes primárias de formulação, sem alegação de validação do GPT.2031 por essas fontes:

1. Russ Tedrake, MIT, *Underactuated Robotics — Multi-body Dynamics*: https://underactuated.mit.edu/multibody.html — dinâmica de sistemas articulados e equações de movimento.
2. Russ Tedrake, MIT, *Underactuated Robotics — Walking*: https://underactuated.mit.edu/simple_legs.html — dinâmica híbrida, contato e limites de modelos simples de caminhada.
3. Russ Tedrake, MIT, *Underactuated Robotics — Humanoid Robots*: https://underactuated.mit.edu/humanoids.html — centro de pressão/ZMP, condições de apoio e restrições de contato.

Os resultados numéricos e escolhas geométricas desta nota são próprios desta rodada; não foram extraídos dessas fontes como dados de um robô existente.
