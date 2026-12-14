# Reprodução finita da revisão R039

Os resultados entregues já foram produzidos; os comandos abaixo são para uma reprodução explicitamente desejada. Eles não executam a captura R038. A fonte original necessária está preservada em `../adaptador/inputs/capture_run_001`; os contratos e o validador estão no pacote do adaptador.

## Recontar a fonte sem executar o adaptador

Na pasta desta revisão:

```bash
python3 recount_source_independently.py --source ../adaptador/inputs/capture_run_001 --output RECONTAGEM_NOVA.json
```

O script recusa sobrescrever o arquivo de saída. A recontagem original está em `RECONTAGEM_BRUTOS_R038.json`.

## Reavaliar somente os resultados já preservados

```bash
python3 judge_independently.py --review-root . --source ../adaptador/inputs/capture_run_001 --run run_001 --output JULGAMENTO_NOVO.json
```

Esse comando não importa o adaptador e não executa sua CLI; reconstitui a correspondência entre os dados originais e os resultados salvos.

## Reproduzir as oito adaptações offline

```bash
python3 run_independent_review.py --adapter-root ../adaptador --source ../adaptador/inputs/capture_run_001 --fixtures fixtures --output run_002
```

O diretório de saída precisa ser novo. O runner copia e fixa o código em `frozen_adapter`, executa uma adaptação da fonte e sete mutações já identificadas como sintéticas, preservando cada stdout, stderr e código de saída. São oito processos da CLI de revisão, sem novos processos produtores/leitores da campanha experimental.

Para reconstruir também as cópias sintéticas em outra pasta:

```bash
python3 build_independent_fixtures.py --source ../adaptador/inputs/capture_run_001 --manifest ../adaptador/SOURCE_MANIFEST.json --output fixtures_novas
```

Uma cópia alterada e seu manifesto derivado nunca substituem a fonte R038. Para ingestão no RAG, conservar os rótulos `synthetic_mutation_for_R039_independent_review`, a origem histórica e a descrição da alteração; não indexar cada cópia como um novo experimento real.

Leia o parecer `REVISAO_R039.md` para os resultados, a interpretação dos estados e os limites. Nenhum comando utiliza rede, X9, CUDA, PostgreSQL ou tokens de terceiros.
