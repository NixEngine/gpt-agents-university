# R034 — lifecycle e recuperação conservadora

Leia CONTRATO_R034.md, PLANO.json e RELATORIO_R034.md. O ensaio único está em run_001; PRECOMMIT.json identifica exatamente seus códigos. A recuperação recomendada é recuperar_v2.py. A v1 e as versões intermediárias/saídas estão preservadas.

## Nova campanha deliberada em diretório novo

Na raiz que contém R031 e R034:

```bash
python R034/adaptador/driver.py --source-root . --output-dir R034/adaptador/run_reproduction --run-id R034-reproduction-explicit
```

O diretório deve não existir. Omitir --run-id gera um UUID novo. Prazos e modos são fixados no plano e o código verifica todos os hashes do precommit antes de agir. A dependência única de dados é `R031/drenagem/resultados/passos/case_32_steps.csv` com hash indicado no plano. Não são necessários códigos externos Gemini/Cedro nem PDF Tesla.

## Recuperação sem repetir efeitos

```bash
python R034/adaptador/recuperar_v2.py R034/adaptador/run_001/ledger.jsonl --output-dir R034/adaptador/recovery_new
```

O diretório de saída também deve ser novo. A recuperação nunca executa produtor, retransmite pedido ou mata PID antigo. Emite PREFIX_VERIFICADO.jsonl, TAIL_PRESERVADO.bin e RECUPERACAO.json. Hora da nova sessão não é comparada a prazos da origem. Planned/start coverage não é fechamento global.

## Conferir o material entregue

```bash
python R034/adaptador/analisar.py
```

Este comando lê o run original e os derivados finais *_v2, conferindo todos os bytes e sem executar filhos. Atualiza somente RESULTADOS_CENARIOS.csv e VERIFICACAO.json.

## Dicionário e organização

- `ledger.jsonl`: configuração, started, intenções, efeitos observados, chunks stdout/stderr, retornos, snapshots e finalizações. Envelope seq/hash/prev_hash e stamp ns/clock_id/epoch_id.
- `APPEND_RETURNS.jsonl`: seq/hash e stamp observado depois de append/fsync retornar; recorded_time não é confundido com esse retorno.
- `write_intent`: write_id, offset e bytes pretendidos íntegros. `write_progress`: accepted_bytes retornado pela chamada; não comprova leitura. `write_failed`: exceção observada, incluindo errno.
- `child_ack`: bytes devolvidos pelo filho, separados do sucesso da chamada write.
- `cleanup_intent/result`: método, motivo e retorno do processo possuído. Recuperação não reaplica esses eventos.
- `processes/Sxx/stdin_intended.bin`: pedido pretendido, que pode não ter sido escrito. stdout.bin/stderr.bin preservam bytes completos do controlador, inclusive após a interrupção de gravação injetada.
- `CONTROLLER_ORACLE.jsonl`: verdade observada nos fixtures S07/S08 e limpeza fora do diário; excluída da lógica de recuperação.
- `recovery_*_v2`: derivados finais. `recovery_*` sem sufixo são v1. `historico` preserva a versão intermediária e seus derivados.
- `fixtures`: cópias derivadas, declaradas, para truncamento e started isolado; não são novas tentativas de aquisição.

Todos os estados físicos atuais continuam desconhecidos. Referência de registro simulado não se torna observação física fresca por ser reconsultada. O protótipo não oferece supervisor geral nem máquina de estados total; veja os limites no relatório.
