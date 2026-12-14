# DeerFlow #9272 — R2, 14/12/2026

Comece por RELATORIO_R2.md. RESULTS_R2.json contém contadores estruturados; TEMPORAL_ACCOUNTING_CONTRACT_R2.json contém a proposta para continuidade GPT.2031.

## Conteúdo

| Diretório | Conteúdo |
|---|---|
| matrix/ | Python, 13 cenários + dois testemunhos, duas execuções completas, TZif, consultas, comparações C++ e checkpoints |
| oracle/ | Código C++20, binário Linux x86_64, fixtures manuais e 32 verificações próprias |
| crash/ | SQLite isolado, processos interrompidos, recuperação, concorrência e snapshot de leitura |
| contracts/ | Cumulativos, revisões, bases incompatíveis e snapshots diferentes |
| upstream/ | Fontes pinadas, autoria, patches, 62 chamadas AST e oito chamadas HTTP isoladas |
| root_sources/ | Verificação direta atual e uma leitura 404 seguida de correção |
| prior/ | ZIP bruto R1 original, relatório e contrato antecedentes |
| raiz | Síntese, contrato, autoria, revisão e minuta de publicação |

A proveniência documental privada é entregue em ZIP separado. Nenhuma linha experimental foi excluída por essa separação. Diretórios __pycache__ não são artefatos científicos e não entram no pacote.

## Reprodução sem sobrescrever as evidências

É necessário Linux com libc/TZif, C++20 e Python 3.12 ou compatível. As versões observadas estão em cada subdiretório. Use um diretório novo para cada execução. O binário distribuído é conveniência; recompilar o código é preferível em outra máquina.

```bash
g++ -std=c++20 -O2 -Wall -Wextra -Werror -pedantic oracle/temporal_oracle.cpp -o /tmp/temporal_oracle_r2
python matrix/run_matrix.py --out /tmp/deerflow9272_r2_reproduction --oracle /tmp/temporal_oracle_r2 --tz-source matrix/run_001/tzdb
```

Escolha caminhos ainda inexistentes. Os comandos exatos originais e stdout/stderr estão nos recibos. Nomes de diretório podem variar. matrix/README_MATRIX.md explica todos os arquivos e a comparação entre run_001/run_002.

Para o crash, copie crash/crash_bench.py para uma pasta nova e execute `python crash_bench.py run` nela. Consulte crash/README.md antes de abrir imagens de recuperação: DB/WAL/SHM devem ser mantidos juntos. Os README de contracts/ e oracle/ contêm seus comandos. A montagem AST/HTTP exige as versões FastAPI/Pydantic indicadas em upstream/replay/http_results/environment.json e não inicia DeerFlow completo.

## Verificar os bytes

Dentro da raiz extraída, execute:

```bash
sha256sum -c SHA256SUMS.txt
```

MANIFEST.json enumera os payloads, tamanhos e SHA-256. Manifesto e checksums não se incluem a si mesmos; o hash do ZIP externo identifica o conjunto final. Hash não certifica completude da telemetria, execução física ou correção científica.

## Continuidade

Não somar a R1 novamente como cobertura inédita. Comparar relatórios apenas com a mesma base, população, escopo, fuso, versão tzdb e snapshot. Verificar writer, transações e autorização reais do serviço continua como integração não executada. O contrato R2 é candidato não implantado.
