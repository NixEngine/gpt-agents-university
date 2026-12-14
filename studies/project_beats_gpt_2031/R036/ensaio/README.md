# GPT.2031 · R036 · Ensaio real e finito de pipe local

Um único run, três casos previamente definidos e cinco chamadas de escrita de dados. O ensaio observou escrita parcial real, EAGAIN enquanto o leitor aguardava comando, progresso após drenagem confirmada e EPIPE depois do fechamento do único leitor. Os três filhos próprios foram recolhidos com retorno zero. Não houve execução de modelos, sensores externos, GPU ou comandos históricos.

| Caso | Intenção integral | Retornos das chamadas | Bytes lidos no arquivo do filho | ACK específico de consumo |
|---|---:|---|---:|---:|
| C01 | 262.144 B | 65.536; EAGAIN; 65.536 | 131.072 B | 2 |
| C02 | 4.096 B | EPIPE | 0 B | 0 |
| C03 | 4.096 B | 4.096 | 4.096 B | 0 |

Em C01, 131.072 bytes pretendidos permanecem não aceitos depois das três chamadas previamente escolhidas. Não houve tentativa posterior de completar o payload. Em C03, a ausência do ACK específico convive com evidência indireta já acessível: o filho processou READ e EXIT em ordem e terminou com retorno zero. A confirmação pelo arquivo de consumo pertence à análise retrospectiva e não altera o snapshot anterior.

## Leitura e reprodução sem novos efeitos do ensaio

O resultado completo está em `JULGAMENTO.json`, com 36/36 grupos próprios de conferência; o relato está em `RELATORIO_R036.md`. Os critérios e o código foram preservados antes do run em `CONTRATO_R036.md`, `PRE_REGISTRO.json` e `PRECOMMIT_CODE.json`.

Para repetir somente a reconciliação dos bytes e registros, a partir desta pasta:

```bash
python analyze.py run_001 --output JULGAMENTO_REPRODUCAO.json
```

O arquivo de saída deve não existir. Essa análise lê o bruto e escreve um novo relatório; não cria filhos do ensaio nem executa comandos capturados. Confira `accepted_for_finite_contract`, `passed`, `total` e os grupos individuais. O exit code zero do analisador indica que o relatório foi produzido; a aceitação está no JSON.

## Nova execução controlada, se deliberadamente desejada

O comando abaixo cria novos pipes e três processos locais. Não é necessário para conferir a rodada preservada. Use um diretório inexistente, sem substituir `run_001`:

```bash
python pipe_experiment.py --output-dir run_reproduction
```

Exige Linux com `fcntl.F_GETPIPE_SZ`, Python 3 e somente a biblioteca padrão. Não há dependências runtime de R031–R035 nem download, CSV externo ou acesso de rede. A capacidade do pipe é consultada, não alterada. A eventual ausência de um fenômeno esperado é preservada como falha; não há repetição automática.

## Organização dos dados completos

- `run_001/CONFIG.json`: ambiente, configuração, hashes do código/contrato/plano, relógio e identidade da execução.
- `run_001/observer.jsonl`: diário integral do controlador, com cadeia de hashes.
- `run_001/C*/intended.bin`: payload integral pretendido em cada caso.
- `run_001/C*/writes/`: todos os segmentos oferecidos, segmentos aceitos e tracebacks de EAGAIN/EPIPE.
- `run_001/C*/consumed.bin`, `reads/` e `child.jsonl`: bytes realmente retornados por os.read ao filho, preservados pelo próprio filho, com seu registro separado.
- `commands.bin` e `child_commands.bin`: bytes enviados ao canal de controle e bytes observados pelo filho.
- `stdout.bin` e `stderr.bin`: canais completos do filho; stdout contém ACKs, não o payload de dados.
- `CONTROLLER_SNAPSHOT.json`: registro anterior ao exame retrospectivo do arquivo de consumo.
- `EXECUTION.*.txt` e `ANALYSIS.*.txt`: stdout/stderr integrais dos executores.
- `PROVENIENCIA.json` e `MANIFESTO_SHA256.json`: origem, limites, tamanhos e hashes; hashes não autenticam a origem.

O padrão de payload tem período de 256 bytes. Conteúdos iguais em offsets separados por múltiplos de 256 não ficam distinguíveis somente pela comparação de bytes. Os offsets e retornos declarados também fazem parte da evidência; este run não prova unicidade dos blocos. A limpeza foi observada nos três filhos; falha do próprio registro antes de `terminate`, falha do host e caminhos de timeout não exercitados impedem transformar esse resultado em garantia geral.

O esquema é novo: `R036.pipe-observation.v1`. R035 admite progresso parcial, mas seu `write_failed` fecha o canal. O EAGAIN recuperável seguido de nova tentativa desta rodada não é apresentado como compatível com aquele perfil.
