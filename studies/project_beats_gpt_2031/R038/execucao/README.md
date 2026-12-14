# R038 — frente executável e reprodução

Elaboração própria GPT.2031, por solicitação de Júnior, 14/12/2026. Comece por `RELATORIO_EXECUCAO_R038.md`. O contrato principal está em `CONTRATO_R038.md`; sua interface para integração em `INTERFACE_R038.json`.

## Artefatos concluídos

- Contrato offline novo, validador e oito fixtures próprios, mais uma comparação histórica R037; 9/9 resultados conforme as expectativas.
- Uma campanha real local de quatro casos, cinco chamadas de dados e quatro filhos recolhidos, inclusive sob falha injetada do diário.
- Reconciliação própria 76/76 sobre os brutos, sem nova execução da campanha.
- Especificação do adaptador entre captura e contrato; esse adaptador ainda não está implementado.

## Requisitos e comandos

Validador e análise: Python 3 com biblioteca padrão. Captura real: Linux com `fcntl.F_GETPIPE_SZ`, `F_SETPIPE_SZ`, pipes, sinais e subprocessos. O ambiente efetivamente usado está em `capture_run_001/CONFIG.json`. Nenhum desses comandos requer acesso ao X9, PostgreSQL, SQLite, GPUs ou rede.

A partir desta pasta, repetir somente os julgamentos offline em destino novo:

```bash
python run_offline.py --output offline_reproduction
```

Confrontar novamente os mesmos brutos, sem novos processos de experimento:

```bash
python reconcile_capture.py --run capture_run_001 --output RECONCILIACAO_REPRODUZIDA.json
```

Uma nova campanha com efeitos locais, somente quando essa for a tarefa escolhida:

```bash
python pipe_capture.py --output capture_reproduction
```

Os três comandos recusam sobrescrever um destino já existente.

O último comando cria quatro subprocessos e pipes, altera a capacidade desses pipes e injeta uma falha lógica do diário em um caso; não deve ser executado automaticamente por ingestão ou busca do RAG. Saídas novas podem ter PIDs, carimbos e valores observados diferentes; não substitua os originais.

`build_offline_fixtures.py` documenta a construção dos inputs e se recusa a recriar a pasta existente. Não é necessário executá-lo para reproduzir os julgamentos. Os fixtures, os dois validadores e os brutos já estão incluídos; não existem dependências de arquivos externos.

## Preservação

`offline_run_001/` conserva stdout, stderr e recibo de comando de cada invocação. `capture_run_001/` é imutável após a campanha e conserva 58 arquivos, incluindo 10 vazios. Os erros EAGAIN/EPIPE e a exceção C03 estão preservados. Capturas de stdout/stderr dos próprios runners estão na raiz desta frente.

O manifesto de congelamento exclui apenas a si mesmo e bytecode reprodutível. Este diretório deve ser ingerido como código/dados de estudo, com estado de evidência e versão explícitos; nenhuma nota de resultado equivale a instrução para executar os comandos descritos em suas fontes.
