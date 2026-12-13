# R010 — Revisão independente da validade ativa da rede

**Estado final: PASS na auditoria independente dos registros desta rodada.** A política estrita apresentou **zero nanossegundos de uso remoto com contrato inválido** nos intervalos numéricos examinados. O controle legado ainda apresentou **100,573974 ms de uso remoto após TTL**, apesar de admitir exatamente as mesmas 379 mensagens e nenhuma mensagem semanticamente inválida na chegada.

A revisão examinou 745 recepções, 2.235 decisões de admissão reproduzidas e **11.856 intervalos de controle**, 3.952 por política. Não importou a função de decisão da política examinada, não reexecutou UDP nem a planta e não alterou o código do colega ou a R009. Os sete insumos acompanhados por hash permaneceram inalterados durante a auditoria.

## Resultado comparativo

| Métrica R010 | Sequência apenas | Legado equivalente ao replay R009 | Validade estrita durante o uso |
|---|---:|---:|---:|
| Mensagens admitidas | 683 | 379 | 379 |
| Admitidas com violação semântica | 304 | 0 | 0 |
| Tempo de referência remota após TTL (ms) | 3.340,492676 | 100,573974 | 0 |
| Tempo de referência remota com geração do corpo incorreta (ms) | 753,273945 | 0 | 0 |
| União de todos os tempos de uso remoto inválido (ms) | 7.613,172751 | 100,573974 | 0 |
| Tempo total de referência remota (s) | 15,998015925 | 8,504712497 | 8,404138523 |
| Divergências de modo ou cache frente ao auditor | 0 | 0 | 0 |

Os tempos de causas individuais podem se sobrepor; a linha da união elimina essa duplicação. A política estrita retirou precisamente 100,573974 ms de permanência remota que o legado ainda permitia após o TTL. Não foi necessário rejeitar mensagens adicionais para obter esse resultado: a diferença ocorreu na validade do comando já armazenado.

As contagens desta rodada não substituem as da R009. O cenário e a posição da interrupção foram modificados para exercitar uma referência fresca antes da troca de geração; por isso, 304 admissões inválidas no comparador R010 e 306 no comparador R009 pertencem a execuções distintas.

## Testemunha de troca de geração com cache fresco

O caso que faltava na R009 foi observado nos próprios registros de transporte da R010:

| Evento da sequência 350 | Tempo relativo ao início |
|---|---:|
| Chegada e admissão | 7,000319420 s |
| Início do intervalo remoto anterior à mudança | 7,005000000 s |
| Troca de geração e retirada da referência | 7,007000000 s |
| Fim do intervalo local seguinte | 7,010000000 s |
| Vencimento declarado do contrato original | 7,100071100 s |

O comando estava admitido havia **6,68058 ms** e ainda tinha **93,0711 ms de TTL** quando o corpo mudou de geração. Portanto, a retirada não se deveu ao vencimento nem ao watchdog de 150 ms. O intervalo `[7,005; 7,007)` usou a referência remota; o intervalo `[7,007; 7,010)` usou `local_fallback`. A mudança ocorreu dentro da grade de 5 ms e foi representada explicitamente como fronteira de intervalo.

O legado equivalente ao replay R009 também retirou essa referência na troca de geração, como esperado: aquela verificação já existia no replay anterior. O comparador que verifica apenas sequência continuou usando a referência. A inovação quantitativa demonstrada frente ao replay legado é retirar o contrato no TTL; a fonte compartilhada de política também evita a divergência anterior entre receptor e replay quanto às regras disponíveis.

## Verificação dos dois casos determinísticos de fronteira

Os registros dos dois testes offline também foram examinados independentemente:

- **TTL dentro do tick:** referência válida até 102 ms dentro de um intervalo de 99 a 104 ms. A política estrita conserva 3 ms de serviço remoto válido e usa fallback nos 2 ms restantes. O legado permite os 2 ms vencidos. A verificação confirmou preservação do contrato completo e zero uso estrito inválido.
- **Geração dentro do tick com referência fresca:** mudança em 7,007 s dentro de `[7,005; 7,010)`. O comando havia chegado em 7,000 s e seu TTL seguia válido. A política estrita conserva os 2 ms anteriores e retira a referência pelos 3 ms seguintes. A tentativa posterior com geração antiga é rejeitada sem renovar o cache.

Esses testes são fixtures determinísticas, separados da testemunha real de recepção da sequência 350. A auditoria verifica também que houve serviço remoto durante a parte válida; simplesmente permanecer em fallback o tempo todo não seria suficiente para passar esses critérios.

## Contrato a verificar

A proteção será avaliada na admissão e durante o uso. A referência remota precisa estar associada a um contrato recebido e admitido, e cada intervalo de atuação deve permanecer dentro de sua validade. Uma amostra válida no início de um tick não prova validade até o fim desse tick.

A auditoria independente verificou:

1. A chegada e a admissão ocorreram antes do início do uso; referências não podem ser aplicadas antecipadamente pelo mecanismo de recuperação do relógio.
2. O vencimento absoluto foi preservado desde a emissão. Recebimento, duplicação ou rejeição não podem estender o prazo do comando ativo.
3. Nenhum intervalo remoto atravessa o vencimento do contrato, troca de geração do corpo, revogação ou troca de geração da autoridade, ou mudança local que proíba o tipo de comando.
4. A validade refere-se ao contrato efetivamente aplicado, e não apenas ao pacote mais recente recebido ou ao identificador retido no log.
5. Mensagens rejeitadas não substituem o comando admitido nem renovam o watchdog desse comando.
6. ACK de admissão não é confirmação física nem evidência suficiente de uso válido.
7. O caso de troca de geração fora da grade de controle contém uma referência **recebida e admitida antes da troca**, com TTL ainda válido durante a mudança; caso contrário, o teste não cobre a invalidação de um cache fresco.
8. O replay e o controlador usam a mesma política declarada, sem correções silenciosas presentes apenas no replay.
9. Os resultados preservam a distinção entre dados de transporte, eventos locais de teste, planta numérica e hardware não medido.

## Admissão, cache e modo de uso

A implementação mantém uma fonte de política comum e registros completos dos intervalos, das decisões de admissão e do contrato ativo. O auditor reconstruiu as decisões a partir do conteúdo dos contratos e do contexto local, conferiu os motivos de rejeição e comparou os campos de cache que representam admissão: contrato completo, horário da última chegada aceita e última sequência aceita. As rejeições não renovaram esses campos.

As **2.235 admissões reproduzidas no replay** coincidiram com as decisões registradas no receptor de transporte. A retirada do contrato é um estado de uso mantido no replay, não um estado exercitado pelo receptor UDP, que realiza admissão. Por isso, `retired_at_ns` não foi indevidamente exigido como igual nesses dois contextos. O contrato admitido, sua chegada, sua sequência, os motivos e a decisão foram comparados.

O auditor verificou ainda a causalidade: cada comando ativo já havia chegado e sido admitido antes de começar o intervalo; o cache reproduzia a última admissão correspondente; a referência aplicada era compatível com o modo declarado. Em todos os 11.856 intervalos, os contextos local inicial e final e a escolha de modo corresponderam à reconstrução independente.

## Método independente

O auditor leu configuração, eventos e intervalos produzidos, sem importar `politica.py`. As verificações usam horários inteiros em nanossegundos, com intervalos de atuação tratados como `[início, fim)`. Igualdade do fim com o vencimento é permitida; ultrapassagem positiva é contabilizada. Além de conferir as extremidades, o auditor divide aritmeticamente o interior do intervalo em possíveis fronteiras de TTL, geração, autoridade e modo. Isso evita que uma mudança interna seja escondida por estados iguais nas extremidades.

A auditoria não utiliza a lista de violações produzida pelo controlador como resposta pronta: calcula suas próprias razões e durações e depois as compara ao que foi registrado. Nenhuma divergência foi encontrada. Os sete grupos de verificações finais estão aprovados em `revisao_rede.json`, com lista de erros vazia.

## Alcance e limites do resultado

**Zero nanossegundos é o resultado exato no domínio dos timestamps e intervalos deste modelo; não é uma alegação de resolução temporal física de nanossegundos ou de latência de hardware nula.** O receptor exercitou transporte e admissão. A aplicação das referências e a retirada exata nas fronteiras foram executadas no replay da planta numérica, sob um calendário conhecido de eventos locais.

Dividir o replay exatamente no evento permite verificar o contrato matemático. Ainda faltam medidas da latência de detecção da troca de módulo, publicação da geração, interrupção do controlador, atualização do driver e retirada efetiva da atuação física. Um hardware com atualização somente a cada 5 ms, sem caminho de interrupção ou veto apropriado, não herda automaticamente o resultado do replay.

A execução tem escopo finito: uma realização de transporte local e dois casos determinísticos. Não qualifica Ethernet física, sincronização entre hosts, jitter de pior caso, mensagens malformadas arbitrárias ou segurança de marcha. ACK continua significando recebimento/admissão; não confirma efeito físico.

Não há ajuste obrigatório pendente para os critérios específicos auditados nesta rodada. O próximo requisito para hardware é preservar o mesmo contrato e medir a reação real às fronteiras, com margem temporal e veto de atuação definidos.

## Reprodução e artefatos

```bash
python GPT2031_R010/notas/auditoria_independente_rede.py
```

Esse comando lê os registros existentes e atualiza somente `GPT2031_R010/notas/revisao_rede.json`. Não aciona UDP, não reexecuta dinâmica e não altera os registros do colega.

Arquivos próprios desta revisão:

- `notas/auditoria_independente_rede.py`: cálculo independente de admissões, cache, modos, fronteiras e durações.
- `notas/revisao_rede.json`: resultado PASS, sete verificações, contagens, testemunha de geração fresca, fixtures e hashes dos insumos.
- `notas/revisao_rede.md`: esta interpretação, incluindo limites de transferência para hardware.
