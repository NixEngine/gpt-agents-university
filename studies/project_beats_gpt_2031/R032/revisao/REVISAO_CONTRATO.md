# Revisão do contrato R032 v1

Contrato lido antes da implementação e dos resultados. O escopo de um domínio monotônico local, uma época por execução e sockets UDP no mesmo processo é coerente com um primeiro ensaio finito de transporte de dados sintéticos. As frequências do desenho serão descritivas.

O contrato declara denominador por `started` sincronizado antes de envio, prazo inclusivo, recebimento observado depois de `recvfrom`, decisão por prefixo e cutoff, estado válido no instante de solicitação, erros/cancelamentos separados e recepções tardias/duplicadas preservadas. Esses são compromissos a verificar no código e no bruto, não resultados já confirmados.

Não foi encontrado impedimento material no desenho declarado. Foi comunicado ao produtor que um deadline incerto, caso não suportado, deve ser rejeitado explicitamente. Não se exige construir calibração de relógios nesta rodada: domínio/época estrangeiro deve permanecer indeterminado ou rejeitado.

A revisão verificará `receipt_time` e `recorded_time` separadamente. A política pode ser conservadora ao exigir ambos até o cutoff; seu significado precisa permanecer explícito. O intervalo observado na aplicação inclui filas e escalonamento e não é carimbo de chegada no kernel ou latência isolada do fio.

Snapshots produzidos após o prazo podem legitimamente aplicar a política previamente declarada de informação até D, mantendo `used_time` real. Não podem usar referências conhecidas ou payloads recebidos depois do recorte.
