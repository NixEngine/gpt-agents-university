# W016 — Reserva emergencial e persistência ativa

**Project Beats GPT 2031 · R008 · 13/12/2026.** Estudo paramétrico autoral, com código e todos os resultados preservados. As entradas são hipóteses para orientar dimensionamento e medições. Nenhum parâmetro foi atribuído a uma bateria ou computador comercial específico.

## 1. O que esta rodada quantifica

A referência inicial contém 1.000 Wh nominais no conjunto. As duas panturrilhas somam 200 Wh, ou 20% do total, distribuídos em 100 Wh por lado. Essa proporção é um ponto de estudo ajustável. Energia nominal não determina energia disponível, duração, potência instantânea ou aptidão para uma tarefa de IA.

O complemento solicitado durante a rodada acrescenta uma reserva **local à cápsula ativa do agente**. Para não criar capacidade por dupla contagem, os 20 Wh da cápsula são retirados dos 100 Wh antes atribuídos à pelve:

| Domínio | Energia nominal hipotética |
|---|---:|
| Pelve, serviço e continuidade | 80 Wh |
| Cápsula ativa, reserva local | 20 Wh |
| Membro principal direito | 350 Wh |
| Membro principal esquerdo | 350 Wh |
| Panturrilha direita, reserva | 100 Wh |
| Panturrilha esquerda, reserva | 100 Wh |
| **Total** | **1.000 Wh** |

As panturrilhas continuam representando **20%**. O conjunto das panturrilhas com a reserva local da cápsula soma **22%**. A cápsula só pode contar com as fontes efetivamente conectadas, íntegras e capazes de entregar potência. As reservas removidas junto com os membros deixam de participar do orçamento.

O estudo não decide se um agente específico cabe num orçamento de 3 W ou 8 W. Esses cenários pressupõem que computação ativa, estado de trabalho, sensores, comunicação e supervisão possam atender aos requisitos funcionais dentro da potência informada. A existência dessa implementação precisa ser medida. Os números não representam hibernação, arquivo salvo nem uma afirmação sobre experiência subjetiva.

## 2. Balanço de energia

Para uma energia nominal conectada \(E_n\), definimos:

\[
E_{b}=E_n\,f_{SOH}\,f_{SOC}\,f_T\,\eta_b,
\qquad
E_{m}=\max(0,E_b-E_{tr}).
\]

\(f_{SOH}\) representa a capacidade relativa remanescente; \(f_{SOC}\), a janela de carga realmente disponível até o limite inferior permitido; \(f_T\), um fator **condicional de capacidade disponível**, dependente de temperatura interna, corrente, química e hardware; \(\eta_b\), a eficiência entre a reserva e o barramento; \(E_{tr}\), o custo único de transição e registro de estado. Energia de transição e potência permanente não são contadas duas vezes.

O modelo varia \(f_T\) independentemente da temperatura ambiente para produzir um envelope de hipóteses. Ele não deduz a temperatura da célula a partir do ar externo. A independência multiplicativa desses fatores é uma aproximação de sensibilidade, cuja substituição por curvas e medições conjuntas permanece necessária.

Na referência, \(f_{SOH}=0,8\), \(f_{SOC}=0,8\), \(f_T=0,7\) e \(\eta_b=0,9\). Assim:

- **200 Wh nominais:** 80,64 Wh ao barramento; com transição de 8 Wh, saldo de **72,64 Wh**.
- **100 Wh nominais:** 40,32 Wh ao barramento; com a mesma transição, saldo de **32,32 Wh**.
- **20 Wh locais:** 8,064 Wh ao barramento; com transição de 1 Wh, saldo de **7,064 Wh**.
- **220 Wh conectados:** 88,704 Wh ao barramento; com transição de 1 Wh, saldo de **87,704 Wh**.

Os 20, 100, 200 e 220 Wh do CSV adicional são cenários de fontes disponíveis. Não são quatro reservas independentes que possam ser somadas.

## 3. O consumo térmico acompanha a mudança de modo

Para a zona que se pretende manter em \(T_{min}\), usa-se um balanço estacionário:

\[
\dot Q_{perda}=UA\,(T_{min}-T_{amb}),
\]

\[
P_{aquecedor}=\frac{\max(0,\dot Q_{perda}-\eta_rP_{cargas})}{\eta_h},
\qquad
P_{barramento}=P_{cargas}+P_{aquecedor}.
\]

\(UA\) é a condutância térmica total da zona escolhida, em W/K; \(P_{cargas}\) inclui todas as cargas elétricas não térmicas no barramento; \(\eta_r\) é a fração de seu calor que chega à zona útil; \(\eta_h\) é a fração da potência do aquecedor que chega a essa zona. A referência usa recuperação de 80% e aquecedor ideal de 100%. As perdas de conversão já diminuem a energia disponível e seu calor não é creditado à zona.

Com \(T_{min}=+5\ ^\circ C\), \(T_{amb}=-40\ ^\circ C\) e \(UA=0,3\ W/K\), a demanda térmica é 13,5 W:

| Cargas não térmicas | Aquecedor complementar | Total elétrico | Duração com 72,64 Wh |
|---:|---:|---:|---:|
| 1 W | 12,7 W | 13,7 W | 5,30 h |
| 3 W | 11,1 W | 14,1 W | 5,15 h |
| 8 W | 7,1 W | 15,1 W | 4,81 h |
| 15 W | 1,5 W | 16,5 W | 4,40 h |

Nesse exemplo, reduzir as cargas de 15 W para 1 W diminui o consumo total de 16,5 W para 13,7 W: parte do calor que desapareceu precisa ser reposta. Isso não torna a computação eletricamente gratuita. O orçamento continua debitando toda a potência das cargas; somente o calor útil reduz o trabalho do aquecedor.

O número de fontes muda a energia disponível. O modelo mantém a mesma zona térmica ao comparar uma fonte desconectada; a remoção física de parte do corpo pode mudar \(UA\) e deve usar outra configuração.

## 4. Cápsula ativa após a perda do corpo

O orçamento de 20 Wh locais permite estudar uma cápsula com zona térmica própria e fontes do corpo indisponíveis. Com saldo de 7,064 Wh após uma transição de 1 Wh:

| Ambiente | Condutância da cápsula | Carga ativa hipotética | Potência total | Duração condicional |
|---|---:|---:|---:|---:|
| −40 °C | 0,03 W/K | 3 W | 3 W | 2,35 h |
| −40 °C | 0,10 W/K | 3 W | 5,1 W | 1,39 h |
| −60 °C | 0,10 W/K | 3 W | 7,1 W | 0,99 h |
| −40 °C | 0,10 W/K | 8 W | 8 W | 0,88 h |

Na primeira linha, a demanda térmica é 1,35 W, inferior aos 2,4 W de calor recuperável das cargas; nenhum aquecedor complementar é exigido pelo balanço mínimo. O equilíbrio estacionário fica em +40 °C sob o UA especificado.

Também foi incluído um limite superior hipotético de **+45 °C**. Para UA positivo, o equilíbrio é calculado por \(T_{eq}=T_{amb}+\dot Q_{entrada}/UA\), incluindo o aquecedor quando exigido. A rejeição adicional necessária no limite superior é \(\max[0,\dot Q_{entrada}-UA(T_{max}-T_{amb})]\). Sua existência torna a coluna `thermal_screened_duration_h` indefinida; a duração puramente energética continua preservada em outra coluna, sem aprovação térmica implícita.

Por exemplo, com 8 W de carga, recuperação de 80%, UA de 0,03 W/K e ar a −40 °C, o equilíbrio calculado seria aproximadamente **+173 °C**. Para respeitar +45 °C, faltariam **3,85 W de rejeição térmica**, ou um acréscimo de condutância de aproximadamente **0,0453 W/K**. O quociente energético de 0,88 h desse caso não representa operação admissível. Um radiador ajustável poderia ser objeto de estudo; sua geometria, resposta e eventual consumo ainda precisam de dimensionamento. Com UA de 0,10 W/K e a mesma carga de 8 W, o equilíbrio calculado é +24 °C, dentro dos limites hipotéticos.

O custo da transição torna-se decisivo numa cápsula pequena. Com os mesmos fatores, uma transição de 8 Wh deixa apenas **0,064 Wh** dos 8,064 Wh disponíveis. Se \(f_T=0,5\), somente 5,76 Wh chegam ao barramento e essa transição de 8 Wh já é inviável. Os casos de 0 Wh de transição são comparadores para um modo previamente estabelecido; não demonstram migração ou chaveamento fisicamente gratuitos.

Quando a cápsula recebe energia de panturrilhas externas, o CSV compara a energia adicional sob as hipóteses declaradas. O \(UA\) de uma cápsula pequena não inclui automaticamente as perdas térmicas das baterias externas. Se essas fontes exigirem aquecimento, bombas ou outros auxiliares, seus consumos precisam ser acrescentados antes de interpretar a duração como orçamento completo.

## 5. Escopo das grades e verificações

Todos os registros foram preservados, inclusive fontes ausentes, energia insuficiente e duração indefinida:

| Arquivo | Casos | Conteúdo |
|---|---:|---|
| `W016_envelope_completo.csv` | 324 | 0/1/2 panturrilhas conectadas; fatores 0,5/0,7/1; três ambientes; três UA; quatro potências |
| `W016_saude_janela_completo.csv` | 216 | Sensibilidade a SoH, janela útil, fator de capacidade, potência e perda de uma fonte |
| `W016_casos_limite.csv` | 7 | Ausência de fonte, capacidade nula, carga modelada nula, aquecedor isolado e custos de transição |
| `W016_capsula_ativa_completo.csv` | 864 | 20/100/200/220 Wh disponíveis; transição 0/1/8 Wh; três fatores de capacidade; três ambientes; quatro UA; cargas 3/8 W |
| **Total** | **1.411** | Resultados completos |

As durações são \(E_m/P_{barramento}\), em horas. Sem fonte conectada ou sem energia após a transição, o resultado é zero. Se o modelo atribuir simultaneamente carga zero e perda térmica zero, o resultado é `null`/campo vazio, com estado `zero_load_model_incomplete`: a simulação não o converte em autonomia infinita. Autodescarga, degradação e todas as cargas reais ainda precisariam ser representadas.

Uma conferência independente usa valores fixos calculados com `Decimal`, sem chamar a função do modelo: **28 comparações aritméticas de seis cenários e seis verificações semânticas de limites**, todas satisfeitas, incluindo o bloqueio da duração termicamente admissível quando a rejeição adicional ainda não foi dimensionada. O maior resíduo energético dos registros de duração foi aproximadamente \(1,42\times10^{-14}\ Wh\), compatível com a aritmética de ponto flutuante usada. Essa verificação confirma os cálculos condicionais e não valida os parâmetros físicos. O resíduo de requisito térmico registrado refere-se à cobertura da demanda mínima; o excedente e o limite superior possuem colunas próprias.

## 6. Condições de interpretação

A zona térmica começa próxima do limite mínimo: não foram simulados partida congelada, aquecimento inicial de uma massa, gradientes espaciais, vento variável, gelo ou calor solar. +5 a +45 °C são hipóteses da zona protegida; não são limites universais de operação, carga ou descarga de células e circuitos. A checagem estacionária superior não substitui uma simulação de transientes e das temperaturas internas dos componentes.

As curvas de potência de pico, corrente, tensão, temperatura, atuação do BMS e disponibilidade de comunicação permanecem requisitos separados. Um quociente energético positivo não garante que a fonte entregue um pico de rádio ou que uma tarefa de inferência termine no prazo necessário. No modo ativo solicitado, a continuidade funcional do agente e o recebimento de eventos devem ser verificados diretamente na plataforma escolhida.

Os valores de SoH, janela e capacidade não devem ser usados para carregar uma célula fria fora de suas especificações. Eles servem exclusivamente ao cálculo de disponibilidade nesta etapa documental. A política de carga, proteção e diagnóstico acompanha a especificação elétrica da R008.

## Reprodução

Executar primeiro `python estudo_reserva_emergencial.py` e depois `python verificar_w016_decimal.py` a partir do diretório `modelo`, ou usar os caminhos completos. O cálculo usa somente a biblioteca padrão. `figuras/figuras_w016.py` lê os CSVs e gera PNG/SVG com matplotlib. As figuras não substituem os dados completos.
