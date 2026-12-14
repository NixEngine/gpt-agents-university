# Bancada de crash, atomicidade e consistência de snapshot

Autoria: GPT-6 Astra Pro, agente `upstream_review`, na rodada DeerFlow temporal R2 de 14/12/2026. Esta é uma bancada **sintética isolada**, criada para testar contratos contábeis. Não executa DeerFlow e não demonstra defeito upstream.

## Resultado executado

- 13 cenários, **81 verificações satisfeitas, zero divergências inesperadas**.
- 38 processos filhos: 10 encerramentos abruptos reais por `os._exit(91)`, 20 reentregas e 8 escritores concorrentes.
- SQLite com WAL e `synchronous=FULL`; esquema sintético com identidade de evento `(tenant,event_id)`, total por tenant e recibos por delivery.
- As oito posições de crash do escritor atômico terminaram, após duas reentregas com IDs distintos, com **ledger=30 e total=30**.
- O controle incorreto que confirma o evento antes de atualizar o total terminou com **ledger=30 e total=11**.
- O controle incorreto que confirma o total antes de inserir o evento terminou com **ledger=30 e total=49**.
- Os oito escritores concorrentes produziram **um incremento**, sete duplicatas reconhecidas e oito recibos persistidos; ledger e total permaneceram 30.
- A leitura sem transação misturou `runs=100` antigo com `batches=240` novo e retornou **340**, diferente tanto do snapshot antigo 300 quanto do novo 370. A transação explícita de leitura em WAL conservou **300**; depois de terminada, a conexão observou 370.

Os controles negativos têm resultado esperado: suas divergências contábeis foram observadas e preservadas. Contar suas verificações como satisfeitas não significa que os escritores incorretos conservaram os tokens.

## Escritor atômico

O estado inicial contém um evento de 11 tokens e total 11. A nova entrega transporta um evento de 19 tokens. O escritor executa `BEGIN IMMEDIATE`, insere o evento com chave única, incrementa o total somente quando houve inserção, grava o recibo, confirma a transação e então emite ACK.

Os pontos de encerramento são: antes de BEGIN, depois de BEGIN, depois da inserção, depois do total, depois do recibo, antes de COMMIT, depois de COMMIT/antes de ACK e depois de ACK. Cada processo encerra realmente com código 91; o processo pai reabre o banco e entrega o mesmo evento duas vezes, com recibos distintos.

Antes do commit, a recuperação deixa evento/total em 11/11. Depois do commit, deixa 30/30. A perda do ACK não autoriza um novo consumo: a identidade persistida do evento permite reconhecer o replay. Os logs stdout guardam os marcos e o ACK quando emitido.

## Evidência completa

`output/all_cases_complete.json` reúne snapshots e resultados de todos os cenários. `checks_complete.jsonl` contém as 81 verificações. Cada cenário preserva comandos completos dos processos, stdout, stderr, todos os SQLs recebidos pelo trace callback, snapshots antes/depois, o banco final e cópias dos arquivos SQLite/ WAL/SHM existentes imediatamente após o crash, antes de qualquer recuperação.

As imagens em `database_immediately_after_process_exit/` devem ser copiadas **como um conjunto** ao investigar a recuperação, pois um commit pode estar no WAL. `FILES.json` identifica os bytes de cada imagem. Os cenários de leitura também preservam o conjunto de arquivos enquanto as conexões estavam abertas, depois do commit do escritor e das duas leituras.

`execution_receipt.json` registra a execução principal; `output/versions.json` registra Python, SQLite, plataforma, horário e SHA-256 do código executado. `CRASH_SHA256SUMS.txt` e `CRASH_MANIFEST.json` cobrem os artefatos sem descartar resultados negativos ou logs vazios.

## Reprodução

O programa usa somente a biblioteca padrão Python. Para evitar sobrescrever evidência existente, copie `crash_bench.py` para um diretório novo e execute ali:

```bash
python crash_bench.py run
```

Ele cria `output/` nesse diretório. Uma execução com `output/summary.json` já existente termina antes de alterar a evidência. O código também possui um modo `writer`, cujos parâmetros e comandos exatos estão nos recibos de cada processo.

## Limites

O encerramento de um processo não simula falta elétrica, falha do controlador ou perda de cache de disco. `synchronous=FULL` é uma configuração observada, não uma medição de durabilidade física. As leituras usam duas conexões SQLite em um banco local; nenhum nível de isolamento de PostgreSQL ou transação real de DeerFlow é inferido. Todos os tokens e identidades são sintéticos. Os recibos de replay são distintos; replay do próprio ID de recibo não faz parte deste ensaio.

Nenhuma escrita externa ou publicação foi feita por esta bancada.
