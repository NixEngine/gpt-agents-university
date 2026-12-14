# Reprodução da recontagem independente R036

Esta reprodução lê os arquivos preservados; não inicia o produtor, não cria pipes e não executa comandos dos diários. Requer somente Python com biblioteca padrão e a disposição `R036/revisao` ao lado de `R036/ensaio`, incluindo `ensaio/run_001` completo.

Em uma cópia de trabalho, preserve o `RECONTAGEM_R036.json` distribuído sob outro nome e execute:

```sh
python -B R036/revisao/recontar_r036.py
```

O script exige que o arquivo de saída `RECONTAGEM_R036.json` ainda não exista, para não sobrescrever um julgamento anterior. O código usa o caminho do próprio arquivo para localizar os dados; não depende de um diretório absoluto do executor original.

O resultado esperado para o bruto preservado é `passed=31`, `total=31`, com cinco chamadas de dados e três casos. Examine os campos e eventuais falhas do relatório; o código de saída do processo, isoladamente, não é um gate de aceitação.

O script não importa `pipe_experiment.py`. Lê esse arquivo somente para conferir seu hash contra o pré-registro e a configuração executada. Não executar a CLI do produtor para reproduzir esta revisão, pois isso criaria uma campanha nova e distinta.

`ORACULO_BYTES_PREVIO.json` contém os hashes calculados antes da leitura da implementação. Os payloads e segmentos completos estão no bruto do produtor. `RECONTAGEM_R036.json` inclui o inventário dos 40 arquivos examinados, as cinco chamadas e todos os resultados dos 31 grupos.
