# Especificações de integração da roupagem GPT.2031 — R038

Pacote dirigido à implantação por Gemini Antigravity na X9, a pedido de Júnior. O pacote contém uma base relacional executável em SQLite, uma proposta correspondente para PostgreSQL/pgvector, contratos de intercâmbio e critérios de aceite para RAG e simulação. **Não é um recibo de implantação na X9.**

## Estado entregue

| Componente | Estado verificável nesta rodada |
|---|---|
| SQLite | DDL executado em banco novo, SQLite3.53.1; 23/23 verificações dirigidas; DB e rastros preservados |
| PostgreSQL/pgvector | DDL escrito e cotejado com documentação primária; nenhum servidor ou cliente `psql` executado |
| Embeddings | Somente vetores sintéticos3D `test_fixture`; nenhum modelo ou corpus embutido |
| Corpus completo | Especificação e catálogo de descoberta; nenhuma alegação de ingestão integral |
| RAM/ECC, GPUs/CUDA X9 | Configuração relatada por Júnior; preflight e medições locais pendentes |
| Simulador avançado | Interfaces e etapas de aceite; implementação CPU/GPU completa pendente |

## Arquivos

- `SPEC_X9_RAG_SIMULADOR.md`: desenho implementável, campos, limites, memória e etapas.
- `sqlite_schema.sql`, `test_sqlite.py`, `PRE_REGISTRO_SQLITE.json`, `run_001/`: DDL e evidência local completa.
- `postgresql_pgvector.sql`: criação de um namespace novo, sem atualização implícita do RAG existente.
- `contracts/`: JSON Schemas e configuração de recursos proposta.
- `READINESS.json`: estados e evidências exigidas para encerrar cada etapa.
- `SOURCE_REGISTER.json`: fontes primárias, cobertura e fatos usados.

Para repetir apenas a suíte SQLite em um destino novo, com Python3 e SQLite3.37+ com JSON1:

```bash
python test_sqlite.py --output run_reproduction
```

O runner recusa sobrescrever a execução anterior. Os inputs sintéticos estão no próprio programa pré-identificado por hash, no banco e no log SQL; stdout, stderr vazio e código de saída estão preservados. Não executa o simulador recebido, modelo de embeddings, GPU, PostgreSQL ou X9.

O primeiro rascunho de teste e pré-registro permanece em `history/`. Antes da primeira execução, dois casos negativos foram corrigidos para que dimensão e comprimento incorretos não fossem confundidos com chave estrangeira ausente ou chave primária duplicada. A suíte efetivamente executada passou uma vez, sem reexecução corretiva.

Este DDL é um núcleo de catálogo, não um serviço RAG completo. Validação de hashes, canonicalização, leitura de objetos, controle de acesso, ingestão, busca vetorial, geração, sincronização e simulador exigem os adaptadores descritos no SPEC. SQLite STRICT pode converter tipos sem perda; o envelope JSON deve rejeitar booleanos em contagens antes de chegar ao SQL. Os testes SQLite não demonstram equivalência de comportamento PostgreSQL.
