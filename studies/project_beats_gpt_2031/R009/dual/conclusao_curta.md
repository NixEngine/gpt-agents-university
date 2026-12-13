# Conclusão curta — R009 dual v2

O modelo foi corrigido e reexecutado uma vez: cada bíceps possui supervisor/proteção/BMS local hipotético de 0,3 W; sensores/rádio/rede permanecem no direito. A cápsula central de 0,1 W executa apenas apoio/sinalização, sem inferência. Na referência o auxiliar permanece central, em 0,6 W. A massa agregada de 1,8 kg inclui esse apoio, mas não possui BOM validado.

A perda do braço cerebral não promete continuidade do agente. O supervisor de 0,3 W do outro braço permanece, sem substituir o cérebro. No cenário de sobrevivência apenas do módulo cerebral, só o respectivo supervisor de 0,3 W recebe energia.

SINGLE_EDF, SPLIT_FIXED e SPLIT_DYNAMIC completam 691 tarefas sem atraso no ensaio; SINGLE_FIFO atrasa 255. Falta o controle SINGLE_EDF_DYNAMIC, portanto não se atribui a economia modelada à separação física. Nenhum watt foi medido.

Os envelopes emergenciais intactos a −40 °C permanecem 10,10 h / 13,64 h / 18,40 h para referência/substituição/adição, condicionais aos UA, cargas e dependências assumidos. A potência corporal de rotina é a mesma entre layouts e não incorpora a massa adicional de SOMA, impedindo concluir seu ganho líquido em marcha.

5.184 casos, 14.976 zonas, 8.000 passos, 2.764 tarefas e 1.200 amostras ARX preservados; dez verificações passaram. Agora 346 casos passam pelo filtro simplificado, sem comprovação de inferência real. O identificador ARX/RLS foi executado separadamente com dados sintéticos. A v1 completa está em desenvolvimento/v1_aux_centralizado.
