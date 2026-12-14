# Correções das fixtures do revisor

A primeira versão passou 30/30 na biblioteca final, mas a inspeção do teste H04 mostrou que a validade terminada em 9 ns mantinha início em 10 ns. Isso era intervalo invertido, não uma referência antiga válida. Corrigi somente a fixture: validade [0,9], referência em 5, pedido em 10. O resultado esperado continua desconhecido no pedido.

No probe de geração anterior ao pedido, também alinhei o carimbo dentro do payload ao carimbo de geração adulterado, para isolar o erro temporal sem acrescentar uma inconsistência secundária de metadados.

O script e os dois resultados da primeira fixture permanecem preservados. A correção dirigida não mudou código nem dados do produtor.

Os probes P07–P09 originalmente descrevem deadlines incertos. O contrato R032 deliberadamente suporta somente deadline escalar; o probe de conformidade exige recusa/indeterminação explícita para a representação com limites extras, em vez de exigir implementação de calibração ou colapsar a incerteza.
