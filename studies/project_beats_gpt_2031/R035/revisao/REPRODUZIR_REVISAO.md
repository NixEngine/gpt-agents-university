# Reprodução delimitada da revisão R035

As pastas `R034` e `R035` devem estar sob a mesma raiz, como no repositório. São necessários o pacote público arquivado R034 e `R035/transicoes`, incluindo `validator.py`, seus vendors e o histórico da primeira implementação. Nenhuma fonte privada, modelo numérico ou execução dos processos descritos nos diários é necessária.

Os scripts são operações sobre arquivos. Não executar `driver.py` da R034 para reproduzir esta revisão.

Para conferir novamente a matriz preservada, use uma cópia de trabalho e nomes novos de saída:

```sh
python -B R035/revisao/avaliar_matriz_r035.py --phase baseline --output REEXECUCAO_BASELINE.json
python -B R035/revisao/avaliar_matriz_r035.py --phase new --output REEXECUCAO_R035.json
```

`--output` é relativo à pasta da revisão e exige arquivo inexistente. A versão nova examinada tem SHA-256 `2beb3d36b9a89c0adfad3366ffffc4e310ec12809a430fc60861ca48b1a88726`. Resultado esperado: 17/17 coincidências na versão nova; na baseline, cinco transições indevidas aceitas e um `AttributeError`, conforme o parecer.

`gerar_matriz.py` documenta a construção das 17 fixtures. `probes_fronteiras_r035.py` documenta a contraprova adicional e a partição em prefixo/sufixo; `probe_recuperacao_baseline.py` reproduz somente a falha estrutural antiga. Para executar esses geradores/probes, use uma cópia limpa sem os respectivos diretórios de saída e arquivos de resultado, preservando a distribuição original. Eles recusam diretórios/relatórios já existentes em pontos de persistência para não ocultar um resultado anterior.

O arquivo chamado `RESULTADO_R035_V1.json` corresponde ao código corrigido; o hash, o parecer e `FALHAS_DA_REVISAO.md` documentam a correção desse rótulo. Para avaliar a versão vulnerável verdadeira, o probe usa `transicoes/historico/validator_v1_legacy.py` com hash fixado, não o nome da cópia rotulada inicialmente.

Os dados completos dos cortes estão em `inspecoes/`. `MANIFEST_REVISAO.json` lista os arquivos finais e hashes; não inclui a si próprio nem caches Python.

O código de saída zero da CLI do produtor significa que o relatório foi produzido, não que a entrada foi aceita: leia `accepted` e `failure`. Do mesmo modo, os scripts da revisão preservam julgamentos e devem ser consumidos pelos campos de resultado, como `matches`, `total` e `checks`; não os use como gate por exit code sem uma verificação explícita do relatório.
