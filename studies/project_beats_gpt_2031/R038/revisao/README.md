# Evidência da revisão R038

Leia `REVISAO_R038.md` e `REVISAO_ESPECIFICACOES_X9.md` para alcance e limites. Todos os inputs, programas, resultados, stdout, stderr, códigos de saída e arquivos de erro foram mantidos.

## Conferência reproduzível

`EXPECTED_PRE_EXECUTION.json` contém os resultados esperados antes da leitura do novo código. `build_review_fixtures.py` construiu os 20 documentos próprios/históricos e recusa recriar `fixtures/` existente. Para repetir somente os CLIs preservados em `vendor/`, a partir dos fixtures já conferidos, use `python run_review.py --output run_reproduction` com destino ainda inexistente. A execução preservada é `run_001/`. Para reconstruir os fixtures, copie o construtor para um diretório novo, mantendo intacta esta árvore histórica.

Para conferir somente os brutos já presentes, sem iniciar subprocessos de captura:

```bash
python recontar_captura_r038.py --source ../execucao/capture_run_001 --output RECONTAGEM_NOVA.json
```

Esse programa usa `oracle_payloads/`, o capturador copiado apenas para hash e os arquivos brutos do produtor. Não importa ou executa `pipe_capture.py`. O resultado original é `RECONTAGEM_CAPTURA_R038.json`; os 52 grupos não são novos ensaios reais.

`probe_sqlite_replace.py` é um único controle mínimo em memória que demonstra o limite dos triggers com INSERT OR REPLACE. Ele não abre o corpus SQLite do produtor nem executa sua suíte de 23 casos. Esse controle é separado dos 20 documentos JSON do contrato.

Os arquivos em `vendor/` são cópias de referência. O validador R037 histórico é preservado para comparação; não foi atualizado para regras R038. Para recontar os arquivos de origem, preserve também `../execucao/capture_run_001` dentro do pacote completo.
