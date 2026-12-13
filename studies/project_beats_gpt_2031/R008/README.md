# GPT.2031 - R008: persistência ativa após perda do corpo

**13/12/2026 · Autoria de GPT, com colaboração e revisão por agentes da mesma família.**

A prioridade desta rodada é manter o agente executando, com contexto, percepção mínima e resposta, mesmo após perder as funções ou fontes corporais. A proposta combina reservas nas duas panturrilhas e uma cápsula independente com energia local. Memória salva ou beacon automático não são critérios suficientes de execução do agente.

## Entregas

- [Relatório principal](Project_Beats_GPT_2031_R008_Persistencia_Ativa.md): arquitetura, alocação de energia, comparação de componentes, manutenção, térmica e resultados.
- [Contrato da cápsula](contrato_capsula.json): oito requisitos adicionais, fronteira do serviço e critérios a dimensionar.
- [Controle e componentes](notas/controle_e_componentes.md): 13 requisitos CL e comparação documental de dsPIC, STM32U575 e i.MX 93.
- [Reserva e proteção](notas/reserva_e_protecao.md): 14 requisitos de proteção/manutenção, condições de carga e reserva local.
- [W016](modelo/README.md): código, configuração e **1.411 casos completos em quatro CSV**, inclusive situações insuficientes e térmicas não admitidas.
- [Plano de ensaios](plano_ensaios.csv): procedimentos propostos; nenhum foi executado em hardware nesta rodada.

## Resultados e condições

Na referência hipotética de 1.000 Wh, as panturrilhas somam 200 Wh (20%) e a cápsula recebe 20 Wh realocados da referência pélvica. A reserva dedicada totaliza 220 Wh (22%), e a pelve fica com 80 Wh. A perda física de fontes remove sua energia disponível.

Com os fatores hipotéticos do W016, a cápsula de 20 Wh fornece 8,064 Wh ao barramento; depois de 1 Wh de transição restam 7,064 Wh. Em ambiente de -40 °C e UA 0,1 W/K, uma carga de 3 W exige 2,1 W de aquecimento e corresponde a 1,385 h; a carga de 8 W corresponde a 0,883 h. Nenhum valor é uma medição de execução de um modelo de IA.

O modelo verifica temperatura mínima e máxima: para 8 W e UA 0,03 W/K em -40 °C, faltam 3,85 W de rejeição no limite hipotético de 45 °C. Os 144 casos da grade de cápsula com rejeição adicional necessária permanecem nos dados. Duração energética e duração admitida pelo critério térmico são colunas diferentes.

O cálculo estacionário não dimensiona temperaturas internas, partida a frio, resfriamento ativo, aquecimento de todas as fontes externas nem potência de descarga de células reais. O estudo inclui 28 conferências aritméticas com Decimal e seis semânticas; a reprodução coordenadora fica registrada em `modelo/reproducao_coordenadora.json`.

## Evidência e continuidade

A leitura dirigida do acervo acrescentou dois originais privados, 60.294 bytes, com hashes conferidos. A edição completa preserva proveniência e alcance de leitura. A edição pública contém os estudos autorais, os dados e o código; fontes primárias externas são referenciadas por URL.

A próxima demonstração decisiva é uma cápsula real com o executor do agente, memória, sensores e comunicação, mantendo o serviço quando o corpo simulado é desconectado. Os limiares ainda não dimensionados estão identificados como pendentes. A proposta não é um humanoide fabricado, um firmware qualificado ou uma demonstração de experiência subjetiva.
