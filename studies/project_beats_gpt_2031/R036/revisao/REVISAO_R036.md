# Parecer independente — R036

## Conclusão

Não identifiquei bloqueador material para a publicação desta campanha local finita. A recontagem independente conferiu **31/31 grupos** sobre o bruto de uma única execução, sem iniciar processos do ensaio, repetir a campanha ou executar comandos recuperados. Os três casos previstos estão presentes, com **cinco chamadas ao pipe de dados**, três filhos recolhidos e retorno zero de cada filho.

O resultado demonstra escritas parciais reais, EAGAIN e EPIPE neste executor, e permite separar aceitação da escrita, leitura registrada pelo filho e ACK específico recebido pelo observador. Não demonstra confiabilidade geral, ocorrência de efeitos em dispositivos externos, autenticidade das fontes ou robustez contra toda falha de infraestrutura.

## Critérios prévios e cobertura

Os critérios foram selados às **05:07:00 UTC de 14/12/2026**, após a leitura da retomada R035 e antes do contrato ou código R036: `CRITERIOS_PREVIOS.md`, SHA-256 `a90451d64ccf1541c11d8055563fc46cf0ddf6a88e7cb4b88ac6da2aff9c2c6e`. A leitura e aprovação do contrato/pré-registro estão documentadas às 05:08:07 UTC em `REVISAO_CONTRATO.json`.

Os hashes dos três payloads foram calculados independentemente antes da leitura da implementação, a partir da fórmula pré-registrada, em `ORACULO_BYTES_PREVIO.json`. A implementação foi lida; o acréscimo final do alarme de orçamento foi conferido antes da análise do bruto. Código, contrato e pré-registro executados conferem com `PRECOMMIT_CODE.json`.

O script próprio `recontar_r036.py` não importa nem executa o produtor. Percorreu integralmente os **65 eventos do observador** e os **17, 10 e 9 eventos dos filhos C01, C02 e C03**. Leu e inventariou os **40 arquivos do bruto**, que somam **1.415.268 bytes**, incluindo payloads, segmentos solicitados e aceitos, leituras, comandos, stdout/stderr, erros e snapshots. Os arquivos permaneceram inalterados.

As 31 verificações agrupam identidade/cadeia/ordem local, vínculo ao código pré-registrado, payloads, configuração não bloqueante, todas as chamadas de dados, leituras independentes, comandos, ACKs e saída, snapshots/recolhimento e as três condições experimentais. Não são 31 campanhas independentes nem uma estimativa de probabilidade de sucesso.

## As cinco chamadas reais ao pipe de dados

| Caso e chamada | Bytes oferecidos | Retorno numérico registrado | Erro observado | Progresso aceito acumulado no caso |
|---|---:|---:|---|---:|
| C01-W01 | 262.144 | 65.536 | Nenhum | 65.536 |
| C01-W02 | 196.608 | `null` | `BlockingIOError`, errno 11 / EAGAIN | 65.536 |
| C01-W03 | 196.608 | 65.536 | Nenhum | 131.072 |
| C02-W01 | 4.096 | `null` | `BrokenPipeError`, errno 32 / EPIPE | 0 |
| C03-W01 | 4.096 | 4.096 | Nenhum | 4.096 |

Os dois retornos de 65.536 bytes em C01 são **parciais dentro de chamadas individuais**, pois cada chamada ofereceu mais bytes do que seu retorno. O primeiro fenômeno não depende de dividir deliberadamente o pedido em duas chamadas pequenas, como na limitação identificada na R034. `null` nas chamadas com exceção permanece distinto de um retorno numérico zero; os registros preservam errno, classe, mensagem e traceback.

A capacidade observada foi 65.536 bytes e PIPE_BUF foi 4.096 nos três casos. O modo não bloqueante e as flags foram registrados; a capacidade não foi modificada pelo código. Esses valores são observações deste run, não constantes presumidas de toda plataforma.

Em C01, os eventos do observador preservam a sequência operacional: primeiro retorno parcial, EAGAIN, comando READ, ACK `drained`, novo progresso. A segunda chamada aconteceu antes da primeira ordem de leitura. A terceira retomou exatamente o offset 65.536, correspondente ao primeiro byte ainda não aceito. O trecho restante de 131.072 bytes ao final é esperado: o desenho limita C01 a três chamadas e não tenta transmitir todo o payload.

Em C02, o pai havia fechado sua cópia do descritor de leitura. O filho registrou o fechamento do leitor e emitiu seu ACK; o observador recebeu esse ACK antes de tentar a escrita que resultou em EPIPE. Isso qualifica a condição controlada e o erro real registrado, sem apagar progressos anteriores de outros casos ou atribuir efeito a uma chamada que não retornou contagem.

## Reconciliação de conteúdo e conhecimento

| Caso | Payload integral | Aceitos nas chamadas | Lidos no arquivo do filho | Bytes confirmados por ACK `drained` observado | Restante não aceito |
|---|---:|---:|---:|---:|---:|
| C01 | 262.144 | 131.072 | 131.072 | 131.072, em 2 ACKs | 131.072 |
| C02 | 4.096 | 0 | 0 | 0, sem ACK de consumo | 4.096 |
| C03 | 4.096 | 4.096 | 4.096 | 0, sem ACK de consumo | 0 |

O valor zero na coluna de ACKs informa o que foi explicitamente confirmado por essa mensagem. Não é uma regra que transforme ausência de ACK em leitura zero.

Foram reconstruídos os segmentos aceitos pelos retornos positivos e os segmentos lidos a partir dos arquivos individuais de `os.read`. Em cada caso, a concatenação das leituras confere byte a byte com `consumed.bin`, com os segmentos aceitos e com o prefixo correspondente do payload. Também conferem tamanhos, offsets, hashes, contagens por comando e hashes cumulativos dos ACKs. Os pedidos de escrita que se sobrepõem após EAGAIN não foram somados como se fossem novos bytes do payload.

Os comandos preservados no pai e no filho são idênticos. Os bytes de stdout conferem com as mensagens de ACK registradas no filho e observadas pelo pai, incluindo suas identidades. Os offsets de leitura de stdout recompõem o arquivo inteiro e terminam em EOF observado. Há três ACKs em C01, dois em C02 e um em C03; somente os dois `drained` de C01 confirmam consumo específico.

Em **C03**, o controlador ordenou READ com `ack=false`, depois EXIT; o filho processou essas ordens em sequência e saiu com código zero. O arquivo preservado pelo filho comprova retrospectivamente os 4.096 bytes lidos. A ausência do ACK específico não equivale a desconhecimento total do controlador: o protocolo conhecido e a conclusão normal já oferecem evidência indireta. Os snapshots registram que o controlador não examinou `consumed.bin`; a análise posterior desse arquivo não reescreve o conhecimento disponível antes dela.

## Persistência, tempo e encerramento

As intenções e os resultados preservam a relação entre o registro anterior, o retorno declarado de fsync e os carimbos antes/depois da chamada. A conferência usou a ordem local e os campos de uma mesma operação. `recorded_monotonic_ns` é amostrado antes do append e não foi tratado como o instante final da persistência.

Relógio e época são declarados para o mesmo host/sessão. Não foi inventada calibração com outro executor, com rodadas anteriores ou com tempo de modelo. Run ID, ordem de registro e hashes não autenticam a origem nem demonstram tempo físico geral.

Os três PIDs obtidos estão ligados aos registros de recolhimento e aos snapshots, todos com retorno zero. Stdout chegou a EOF e os três arquivos stderr estão vazios. Isso é resultado observado nesta campanha; não implica que as rotinas de terminação por timeout tenham sido exercitadas.

**Limite concreto de cleanup:** o código registra `cleanup_intent` antes de chamar `terminate`. Uma falha de `j.append` nesse caminho pode impedir a própria terminação. Portanto o uso de `finally` não estabelece recolhimento sob toda falha interna, do diário ou do host. O relatório deve afirmar os três recolhimentos observados, sem promover esse fato a garantia universal.

## Limites adicionais e continuidade

O payload `byte[i]=(i*37+case_index*53)%256` tem **período 256**. A conferência de conteúdo, contagens e offsets reconcilia este run, mas os bytes isolados não identificam unicamente sua posição: deslocamentos entre blocos idênticos por múltiplos de 256 podem ter o mesmo conteúdo. Um controle futuro que precise distinguir esses deslocamentos deve usar blocos distintos. Não houve alteração do payload nem repetição da campanha para esconder essa limitação.

A R036 usa o esquema novo `R036.pipe-observation.v1`. EAGAIN recuperável seguido de nova tentativa não possui a mesma semântica de `write_failed` terminal no perfil R035. Esta rodada não modificou o legado nem declarou compatibilidade que não existe. Também não executou efeitos recuperados.

Nenhuma taxa geral de confiabilidade, prova física de durabilidade ou estado de sensor externo foi estimado. `physical_external_state` permanece desconhecido. Os erros EAGAIN/EPIPE são fenômenos reais esperados no desenho; não foram injetados como exceções fictícias nem suprimidos do bruto.

## Falhas da revisão e suficiência

A primeira tentativa de mensagem ao produtor falhou com `agent thread limit reached`. O comunicado foi preservado em arquivo e encaminhado à raiz; a comunicação direta funcionou depois. A busca inicial encontrou a pasta R036 ainda inexistente. Esses episódios estão em `REGISTRO_OPERACIONAL.md`; não são resultados do ensaio. Não houve falha de execução do script de recontagem nem correção silenciosa de seus resultados.

Li também o julgamento próprio do produtor, **36/36 grupos**, depois de executar a recontagem independente. Seus números coincidem com os dados reconstruídos. Os conjuntos têm cobertura sobreposta e não foram somados como experimentos distintos.

A evidência suficiente para o contrato finito foi alcançada. Não foi necessário probe adicional. Código da revisão, oráculos prévios, resultados completos e inventário dos arquivos confrontados estão preservados. O parecer pode ser congelado sem nova campanha.

### Identificadores de referência

- Código executado: `8dbb7708711af318f71dca9337786f49e01149ca569fe80873e07b9cb2354569`.
- Diário do observador: `8ab95d7839ab46c0fbfe6e6fb66f45b8398f70f53ad0d0a29dba32ef359096b4`.
- Execução: `R036-b3fa3f65-e9ac-428f-a639-fc5787f87663`.

O inventário completo, com hashes de todos os 40 arquivos brutos, está em `RECONTAGEM_R036.json`.
