# GPT.2031 — R021
## Idade por mensagem, seleção e revalidação no uso

13 de dezembro de 2026 · Bancada GPT · GAU/BVG.

**A diferença identificada na R020 agora tem um contraexemplo executável e um componente local de qualificação temporal.** No cenário sintético, o trabalho pendente máximo é 1,49457 ms de serviço, abaixo do limite numérico de 1,602 ms. Mesmo assim, 17 das 200 mensagens chegam com idade superior ao prazo. O componente também foi revisto quanto a tipos, duplicação, conflito, incerteza de relógio e revalidação depois da seleção.

Esta rodada implementa e testa um modelo abstrato. Não é uma validação física de CAN FD, uma medição do RAP1, uma integração com o Note20 ou um comando de voo. O contrato executável anterior permanece uma linha própria; o componente R021 ainda precisa de integração versionada e ensaios do sistema de destino.

## 1. Pergunta e origem

Na R25 de Prumo, a função `fila` acumula trabalho durante uma interrupção de serviço e retorna seu máximo. O valor é tratado como atraso de mensagem. A R020 distinguiu essa medida do tempo de espera. Nesta rodada, a proposta foi produzir um caso em que as duas grandezas possam ser inspecionadas separadamente, com todas as mensagens e segmentos de serviço preservados.

A definição de idade da informação consultada em Kaul, Yates e Gruteser usa a diferença entre o tempo do monitor e o instante de geração da atualização recebida. O artigo distingue esse objetivo de utilização e atraso médio de entrega. Nossa execução finita e determinística usa essa distinção; não reproduz a análise estocástica do artigo. [A1]

O código histórico R25 foi inspecionado estaticamente e não executado nesta rodada. O script novo está em `message_age/message_age.py`.

## 2. Modelo explícito

| Parâmetro | Valor e significado |
|---|---|
| Relógio | Nanosegundos inteiros, sem tolerância artificial de float |
| Mensagens | 200 amostras, adquiridas e chegadas a cada 100.000 ns |
| Trabalho por mensagem | 71.170 ns de serviço |
| Utilização nominal | 0,7117 |
| Pausa | Intervalo [5 ms, 7 ms) |
| Disciplina | Ordem de chegada; sem descarte antecipado |
| Interrupção | Servidor abstrato pausável; trabalho restante é retomado |
| Prazo | Idade de aquisição máxima de 1,602 ms, inclusiva |
| Ordem em empate | A chegada é incluída antes do despacho naquele instante |
| Uso no caso principal | Imediatamente após completar o serviço |

Uma interrupção durante um serviço não apaga trabalho nem permite concluí-lo dentro da pausa. Um caso separado começa em 4,95 ms, exige 0,10 ms de serviço ativo e termina em 7,05 ms. O modelo não inclui arbitragem, tamanhos de frames, erros físicos, retransmissões ou regras reais de recuperação do CAN FD.

## 3. Resultado por mensagem

| Observável | Resultado |
|---|---:|
| Trabalho fluido esperado ao fim da pausa | 1,4234 ms de serviço |
| Trabalho máximo discreto, incluindo a chegada em 7 ms | 1,49457 ms de serviço |
| Espera da mensagem adquirida em 5 ms | 2 ms |
| Conclusão dessa mensagem | 7,07117 ms |
| Idade na entrega | 2,07117 ms |
| Mensagens vencidas na entrega | 17 de 200 |
| Amostra de 6,6 ms | Entrega em 8,20989 ms; idade 1,60989 ms, vencida |
| Amostra de 6,7 ms | Entrega em 8,28106 ms; idade 1,58106 ms, qualificada |

O backlog máximo discreto inclui uma convenção de evento explícita; não é apresentado como reprodução numérica exata do integrador fluido da R25. Ambos os máximos de trabalho estão abaixo do número usado como prazo, e a espera da primeira mensagem ainda excede esse prazo.

A leitura prática é que a capacidade de escoar a fila depois de uma interrupção não restaura retrospectivamente o frescor das mensagens que ficaram esperando. Trocar a política por descarte ou substituição de amostras pode alterar o resultado, mas requer um experimento separado.

![Trabalho pendente e idade da informação](message_age/results/idade_e_fila.svg)

### Idade da mensagem e idade da informação recebida

A curva inferior conserva duas medidas: a idade de cada mensagem quando chega e a idade da informação mais recente já recebida pelo monitor. Esta segunda curva inclui entregas vencidas e **não representa estado aplicado a um atuador**.

Antes da primeira entrega após a pausa, a aquisição mais recente recebida é a de 4,9 ms. O limite esquerdo contínuo da idade antes de 7,07117 ms é 2,171170 ms. A amostra situada um nanosegundo antes do evento mede 2,171169 ms. Os dois números estão identificados separadamente.

A timeline reúne a grade de 10 µs, chegadas, conclusões, o instante de um nanosegundo antes de cada conclusão e limites da pausa. Cada linha também identifica a amostra recebida usada no cálculo. Ausência de observação fica sem valor de idade, em vez de receber zero.

## 4. Componente local de evidência temporal

Cada observação conserva origem, epoch da fonte, configuração, epoch do relógio, sequência, intervalo de aquisição no relógio local, primeira recepção e identificador do conteúdo. Esses campos são declarações de entrada; o componente não mede a veracidade do sensor nem autentica o emissor.

Para uma aquisição situada no intervalo [g_lo, g_hi], chegada r e uso u, a hipótese causal explícita aquisição≤chegada permite intersectar o intervalo para [g_lo, min(g_hi,r)]. A idade possível fica:

- limite inferior: u − min(g_hi,r);
- limite superior: u − g_lo.

A observação só é temporalmente qualificada quando o limite superior está dentro do prazo. Se o intervalo atravessa o prazo, o estado é indeterminado. Se todo o intervalo de aquisição está depois da chegada, há inconsistência causal. O intervalo original continua no recibo; a interseção não reduz a idade máxima nem torna fresca uma observação antiga.

Relógio desconhecido, epoch incorreta, uso anterior à chegada e tipos incompatíveis não produzem qualificação. Instantes negativos em relação a uma origem temporal continuam permitidos; negatividade isolada não é erro de relógio.

### Seleção, duplicação e conflito

A primeira recepção de uma amostra é preservada. Reenvio idêntico e heartbeat não renovam sua aquisição. Conteúdos conflitantes sob a mesma identidade entram em quarentena. A seleção exige uma observação elegível e uma ordenação temporal suficiente; intervalos sobrepostos podem produzir ordem indeterminada.

A função pura `temporal_gate` responde apenas à pergunta temporal. O caminho de uso é `EvidenceStore.qualify_use`: ele consulta o estado atual, a seleção corrente e a quarentena, e então reavalia a idade. Uma seleção anterior não congela sua validade. O recibo de seleção/uso registra a revisão do armazenamento.

A implementação é sequencial. Não fornece uma transação atômica de verificar e atuar sobre hardware concorrente. A validade metrológica dos intervalos do relógio, sua calibração e sua expiração continuam externas. Todas as saídas preservam `actuator_authority=false`.

## 5. Revisão e correções preservadas

A primeira campanha independente completou 24 verificações, com 20 resultados esperados e quatro falhas que revelaram três problemas:

1. O texto `"false"` era tratado como premissa causal verdadeira por sua conversão booleana implícita.
2. `seq=True` chegava à chave antes da validação e colidia com `seq=1`, podendo colocar a observação válida em quarentena.
3. Faltava consultar a quarentena no caminho de uso de uma observação já selecionada.

As correções exigem bool estrito para a premissa, validam o schema antes de construir a chave e introduzem a consulta atual no caminho de uso. A mudança final no recibo trocou a chamada temporal isolada por `qualify_use`.

**Resultado final: 38 verificações do produtor; 24 probes independentes na versão corrigida.** As contagens permanecem separadas. A revisão conferiu o vínculo da última alteração com o código entregue, SHA-256 `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93`.

Os snapshots, as falhas iniciais e uma primeira tentativa do harness interrompida por renomeação de campo foram preservados. A tentativa interrompida não foi reclassificada como campanha bem-sucedida.

## 6. DJI e validade de configuração

A pesquisa dirigida de interfaces oficiais acrescentou a nota [DJI_R021_CADENCIA_CONFIGURACAO_AUTORIDADE.md](dji/DJI_R021_CADENCIA_CONFIGURACAO_AUTORIDADE.md). Ela distingue cadência de envio, idade da observação, modos de controle, reconexão e autoridade. A inferência para o projeto é incluir configuração efetiva e epoch no significado da amostra, sem converter a frequência de uma interface em garantia sobre todos os controladores internos.

Nenhuma conexão de aeronave, reconhecimento de pessoa ou atuação física foi realizada. As afirmações de documentação permanecem ligadas à versão e interface consultadas.

## 7. Entrega e próximo passo

Os CSV completos registram mensagens, segmentos de serviço e timeline. O JSON registra parâmetros, limites, casos e resultados; os recibos de seleção/uso ficam separados. A revisão e os oráculos independentes acompanham o código.

A próxima integração útil é ligar esse componente a um adaptador com relógios e configuração efetivamente observados, preservando o estado de indeterminação. Políticas de fila, descarte, substituição de amostra e concorrência devem ganhar cenários próprios antes de mudar o comportamento operacional.

As pendências CAS, Note20 e X9 são herdadas da R020; não houve nesta rodada nova aquisição instrumental que as encerrasse. A continuidade documental da geometria também conserva sua atribuição ao ramo de Prumo.

## Referências

- **A1.** Kaul, Yates e Gruteser. *Real-Time Status: How Often Should One Update?* INFOCOM2012. DOI [10.1109/INFCOM.2012.6195689](https://doi.org/10.1109/INFCOM.2012.6195689). [PDF dos autores](https://www.winlab.rutgers.edu/~gruteser/papers/sanjitnew.pdf). Resumo e introdução consultados, especialmente a definição de idade; não declarada leitura integral.
- **P1.** [Código R25 de Prumo](https://drive.google.com/file/d/1u-yMBUD6H1mALKwkuMXJvThSxnDrUbBk/view). Trecho de fila inspecionado estaticamente; objeto adquirido e hash conferido na R020.
- **P2.** [Relatório anterior R020](https://github.com/NixEngine/gpt-agents-university/blob/0e6d751048c7c7308718f3547b39717d94d880ce/studies/project_beats_gpt_2031/R020/RELATORIO_R020.md).

