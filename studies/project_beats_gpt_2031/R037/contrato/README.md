# R037 — contrato offline de escrita e evidência

## Resultado

**20/20 expectativas previamente registradas corresponderam na suíte inicial:** seis casos aceitos e 14 rejeitados pelos motivos previstos. São casos sintéticos finitos de um esquema novo, não uma amostra de falhas físicas ou uma campanha repetida de pipe. Houve 20 invocações locais da CLI Python para julgamento, sem nova campanha de produtor/leitor, rede, X9, GPU, sensor ou atuador.

A primeira versão do validador e as expectativas foram identificadas antes da execução em `PRECOMMIT_CODE.json`. Contrato e pré-registro precedem o código. O validador julga registros declarados sob regras explícitas; não certifica que suas escritas, leituras ou saídas ocorreram materialmente.

## Reprodução

Python 3 e biblioteca padrão. O diretório é autossuficiente: não requer baixar R036 nem gerar novamente as entradas. A execução de um caso não emite comandos históricos, não abre rede e não cria um destinatário:

```sh
python validator.py fixtures/P01_partial_would_block_retry.json
python validator.py fixtures/N02_retry_after_terminal.json
```

O primeiro retorna `exit 0` e `accepted=true`; o segundo retorna `exit 2` e `accepted=false`. Para reproduzir toda a suíte em um diretório novo:

```sh
python run_suite.py --output run_reproduction
```

O runner se recusa a sobrescrever diretório existente. Ele faz 20 invocações da CLI, preserva stdout, stderr e exit codes e escreve `JULGAMENTO.json`. Retorna 0 se todas as expectativas corresponderem, ou 1 se houver divergência. `build_fixtures.py` é o gerador original; não é necessário para julgar as fixtures incluídas. Ele sobrescreve entradas ao ser deliberadamente executado. Use uma cópia se quiser regenerá-las, preservando a edição congelada.

## Arquivos e entradas completas

`CONTRATO_R037.md` define os campos e limites; `ADENDO_CONTRATO_R037.md` qualifica o orçamento de permissões sem alterar o contrato prévio. `PRE_REGISTRO.json` fixa o plano. `EXPECTED.json` registra as 20 expectativas antes do julgamento.

`fixtures/` preserva cada documento completo, inclusive bytes hexadecimais oferecidos, aceitos e confirmados. `payloads/` conserva os binários originais e os conteúdos alterados. `run_001/` contém 60 arquivos de captura — stdout, stderr e exit code de cada caso — mais o julgamento agregado. Os stderr vazios são preservados. `MATRIZ_RESULTADOS.json` apresenta as quantidades sem substituir as capturas.

`PRECOMMIT_CODE.json` identifica contrato, código e expectativas. O manifesto final identifica também o runner, a documentação e todos os demais arquivos. O parecer independente fica em `R037/revisao`, fora deste diretório.

## Blocos distinguíveis

O payload de 768 bytes contém três blocos de 256 bytes. Cada bloco começa com seu índice em oito bytes big-endian; o restante tem preenchimento determinístico SHAKE256. O validador exige índice posicional, distinção dos blocos completos e vinculação exata aos bytes declarados. Ele não exige o mesmo preenchimento SHAKE256: outro preenchimento que satisfaça o contrato também é admissível.

Os cabeçalhos distintos eliminam a igualdade entre esses blocos completos. Bytes individuais e subsegmentos podem se repetir. Não se afirma autenticação da origem, unicidade criptográfica ou resistência à substituição coerente de todo o documento.

## Estados e evidências

O progresso aceito altera o cursor. EAGAIN é registrado com `returned=null` e `accepted_hex` vazio, mantendo o cursor. A retentativa requer uma permissão apoiada em ACK que acrescentou cobertura direta depois do bloqueio e orçamento de retentativas disponível. Isso autoriza logicamente a tentativa; não garante espaço real no canal.

O orçamento geral de chamadas é verificado na escrita efetiva. Uma permissão pode ficar pendente quando a próxima chamada já seria rejeitada por esse limite. EPIPE fecha novas escritas; ainda admite confirmação de intervalos previamente aceitos.

Um ACK idêntico repetido é idempotente. Uma identidade repetida com conteúdo diferente é conflito. Cobertura direta é união de intervalos, não soma dos comprimentos dos recibos. Intervalos sobrepostos são admitidos como declarações sobre leituras identificadas; o esquema não modela o cursor físico de um leitor de pipe.

A inferência exige uma leitura declarada seguida de saída zero sob `ordered_exact_reads_before_exit.v1`; o rótulo sozinho é rejeitado. São premissas verificadas estruturalmente, sem autenticação. Evidência retrospectiva confronta bytes de uma leitura identificada e permanece em outro canal. Cada prefixo validado produz seu próprio snapshot.

A contagem de cobertura pode ser zero quando nenhum intervalo foi confirmado. O valor de evidência nesse canal é `null`, com estado `absent`. `physical_consumed_bytes` permanece `null` em todos os casos. Não há representação de medição física de consumo, inclusive zero medido. Aceitação também não significa payload completo: P02 é um prefixo válido com 256 bytes aceitos e 512 não aceitos após EPIPE.

## Limites

Escritor único, registros atômicos de chamada e resultado, até 128 eventos e payload de até 4.096 bytes. Sem concorrência, inferência temporal, erro no meio do append, reboot, host hostil, autenticação de ACK ou estimativa de taxas de falha. A limpeza independente de falha do diário permanece pendente. R035 mantém `write_failed` terminal; não se afirma adaptação automática de R036.
