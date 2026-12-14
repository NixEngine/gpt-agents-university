# R031 — critérios prévios de revisão da aquisição/drenagem

Estabelecidos após leitura integral do protocolo R030 e antes da leitura dos resultados ou fontes selecionadas pelo produtor R031.

1. **Natureza da evidência.** Distinguir pedido, recibo narrativo, comando, stdout/exit code, log bruto e medida física. Uma declaração de execução é evidência desse relato; validação física requer origem e instrumento adequados.
2. **Cobertura.** Registrar cada arquivo lido, seu hash, bytes/linhas e limite de leitura. Metadados e títulos não contam como leitura do conteúdo. Arquivo ausente não é medição ausente ou execução falha sem evidência adicional.
3. **Unidade e denominador.** Estimar chegada somente com universo de tentativas definido, identificadores e inclusão explícita de timeouts, falhas, cancelamentos e observações ainda censuradas. Pacotes recebidos isoladamente não fornecem denominador.
4. **Tempo.** Conservar clock_id, epoch/reinícios, unidade e semântica de cada instante. Só subtrair relógios comparáveis ou convertidos com incerteza qualificada. Um horário de publicação não é o tempo de geração nem recebimento do sinal observado.
5. **Prazo e censura.** Distinguir ausência até o prazo, entrega tardia, perda definitiva e fim do acompanhamento. Intervalo que cruza o prazo mantém classificação indeterminada; não recebe probabilidade sem distribuição.
6. **Estado de referência.** Preservar origem, instante/intervalo de validade e cobertura da referência inclusive nos timeouts. Não converter retrospectivamente estado medido depois em estado passado.
7. **Configuração.** Separar versões, modos, cargas, sensores e políticas. Transferência de medição entre configurações exige justificativa documentada.
8. **Coerência e cálculos.** Conferir números derivados contra linhas originais e unidades; executar verificação independente apenas quando existirem dados adequados. Rejeitar resumos que extrapolem observação pontual para taxa ou série.
9. **Desconhecidos.** Campo indisponível permanece null/indeterminado, com motivo. Não preencher lacunas com valores plausíveis nem interpretar sucesso de comando como cumprimento de todas as asserções.
10. **Conclusão.** Indicar separadamente o que os arquivos permitem reproduzir, o que apenas relatam e o que continua não identificado. Nenhuma conclusão deve tratar circulação de mensagens como aceite, ação de agente ou confirmação de estado físico.

Escopo desta revisão: fontes efetivamente recuperadas em R031 e mapeamento ao protocolo R030. Não é nova certificação da X9, autenticação externa ou releitura integral das rodadas anteriores.
