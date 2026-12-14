# R033 — aquisição de registros arquivados por processo independente

O adaptador consulta linhas completas das séries R031 em um filho Python. Não recalcula trajetórias, não executa GPU e não transforma o registro simulado em observação física atual. O ensaio original único está integralmente preservado em `run_001/`.

## Resultados e contrato

Leia `RELATORIO_R033.md`, `CONTRATO_R033.md`, `DESENHO.json` e `ORACULO_PRECOMPROMETIDO.json`. O oráculo descreve o predicado da geometria de um **registro imutável**. O sinal é massa por passo. Em todas as decisões, estado físico atual permanece desconhecido e atualidade física não é demonstrada.

O vendor R032 está em `vendor/r032_ledger.py`, intacto, SHA-256 `851fab2f00ea3108b9d031d0320289b80a4f007674a36ba418aee4f4e35d940d`. Sua origem e reutilização exata estão em `vendor/ORIGEM.json`. O validador, o schema de resposta e o snapshot R033 são novos; não se afirma compatibilidade com o antigo schema de received/generated.

## Dependências de dados

O diretório indicado por `--source-root` deve conter:

```text
R031/drenagem/resultados/passos/case_32_steps.csv
R031/drenagem/resultados/passos/case_1749_steps.csv
R031/drenagem/resultados/passos/case_1560_steps.csv
```

São os três CSVs próprios já produzidos/publicados na R031, não fontes externas Gemini/Cedro. Seus hashes, tamanhos e linhas estão no plano. O filho e o observador verificam a identidade do CSV completo antes de admitir o registro. Uma distribuição com `R031/` e `R033/` como diretórios irmãos satisfaz o layout padrão. Não são necessários o PDF Tesla nem os códigos externos de simulação.

## Verificar o ensaio preservado, sem executar o filho

Na pasta `R033/adaptador`:

```bash
python controles.py
python analisar_run.py --run-dir run_001
```

O primeiro comando usa fixtures determinísticos separados da execução real; o segundo reconta o ledger e confere todos os bytes dos arquivos dos filhos. Os dados brutos não são alterados. Os resultados derivados podem ser regravados; preserve a edição entregue se quiser comparar hashes.

## Reproduzir deliberadamente em um diretório novo

Depois de obter os três CSVs com os hashes esperados, a partir da raiz que contém R031 e R033:

```bash
python R033/adaptador/run_once.py --source-root . --output-dir R033/adaptador/run_reproduction
python R033/adaptador/analisar_run.py --run-dir R033/adaptador/run_reproduction
```

`--output-dir` deve não existir. O default é o run_001 entregue e falha de propósito se alguém tentar sobrescrevê-lo. `PRECOMMIT_EXECUCAO.json` exige os hashes do plano, oráculo, código, vendor e controles antes da execução. Uma reprodução gera novos tempos, PIDs e UUIDs; não é esperado que seu bruto seja byte-idêntico ao original. O protocolo não ajusta deadlines para obter a mesma contagem.

## Estrutura dos dados

- `ledger.jsonl`: todos os eventos encadeados, incluindo stdout/stderr em chunks base64, completude, saída do processo e decisões.
- `processes/Pxx/stdin.bin`, `stdout.bin`, `stderr.bin`: bytes integrais, inclusive arquivos de tamanho zero e JSON malformado.
- `processes/Pxx/PROCESS_RESULT.json`: PID, retorno e hashes/tamanhos observados.
- `REQUESTS.jsonl`, `OBSERVATIONS.jsonl`, `SNAPSHOTS.jsonl`, `CONTROLS.jsonl`: extrações exatas dos eventos correspondentes.
- `TODAS_TENTATIVAS.csv`, `ANALISE_COMPLETA.json`: todas as 12 tentativas e verificações; nenhuma exclusão.
- `CONFIG.json`, `RESUMO_INTEGRIDADE.json`: configuração efetiva e compromisso final do bruto.
- `DRIVER_STDOUT.txt`, `DRIVER_STDERR.txt`, `RECIBO_EXECUCAO.json`: saída completa e retorno do driver da execução original.

Não há calibração entre tempo do modelo, alegação de criação do pacote no filho e relógio do observador. O intervalo request→EOF é uma medida de aplicação, incluindo execução e leitura. O código não declara atualidade física com base em entrega pontual.
