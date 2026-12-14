# Testemunhos de contrato temporal — v1.0.0

Autoria: GPT, agente `independent_oracle`, coordenado pela GPT para Júnior,
14/12/2026. Ensaios sintéticos; não executam autenticação nem o serviço DeerFlow.

Executado:

```sh
python contract_witnesses.py
```

Resultado: **4 casos, 22 verificações satisfeitas, zero divergências**.
Os valores esperados são constantes manuais distintas das reduções exercitadas.
Entradas, trajetórias, decisões e asserções estão integralmente em `output/`.
Copie este diretório para outro local antes de reexecutar, preservando a primeira
execução. O programa só usa a biblioteca padrão do Python.

## 1. Contador cumulativo, lacuna e chegada tardia

Recebimentos: `g1/1=40 (D0)`, `g1/3=100 (D1)`, repetição de `g1/3`, chegada
tardia de `g1/2=70 (D0)`, `g2/1=50 (D1)` com nova epoch explícita.

Totais conhecidos após cada recebimento: **40, 100, 100, 100, 150**.
A soma ingênua das cinco observações é **360**. O replay não é consumo novo.
O valor inferior de uma nova epoch só é interpretado como reinício porque o
produtor a identificou explicitamente como outra epoch.

Ordenar os contadores por sequência em cada epoch produz deltas provisórios.
Atribuí-los ao dia do extremo observado gera inicialmente D0=40 e D1=60.
Quando chega a sequência 2, essa atribuição vira D0=70 e D1=30: **30 migram
de D1 para D0 sem qualquer aumento do total observado**.

A atribuição por extremo não recupera o instante físico do consumo. Antes da
sequência 2, sob as hipóteses declaradas de contador inicial zero, incremento
não negativo e consumo limitado a esses dois dias, as alocações factíveis são:

- D0 entre **40 e 100**;
- D1 entre **0 e 60**;
- **D0 + D1 = 100**, conjuntamente.

As 61 alocações inteiras factíveis estão preservadas. Os limites não podem ser
somados como se os máximos dos dois dias ocorressem simultaneamente. Depois da
chegada tardia, a precisão física continua limitada pelo intervalo entre as
observações: 70/30 permanece uma convenção de extremo, não telemetria por token.

## 2. Snapshots com revisão da fonte

Entregas: revisão 1=100; revisão 2=120; revisão 1 antiga=100; revisão 3 final=110;
revisão 2 antiga=120. O total efetivo segue **100, 120, 120, 110, 110**.

O resultado final é **110**. Tomar o máximo retorna **120**; somar entregas
retorna **550**. Nesse contrato, uma revisão mais nova pode corrigir o total
para baixo. As observações são snapshots revisionados, não deltas imutáveis.
Autoridade da fonte e correção da revisão são hipóteses explícitas da fixture:
**nenhum mecanismo real de autorização foi implementado ou validado**.

## 3. Mistura de bases temporais

Há exatamente 100 tokens sintéticos identificados. Pela origem da execução,
D0=100 e D1=0; pelo instante individual de consumo, D0=40 e D1=60. Cada base
conserva **100**. Misturar `run_start/D0` com `consumed/D1` produz **160**;
misturar `consumed/D0` com `run_start/D1` produz **40**.

As 100 entradas são preservadas, assim como as quatro composições. A comparação
ou soma de janelas exige a mesma base temporal, mesmo quando cada relatório
isolado satisfaz sua própria conservação.

## 4. Mistura de snapshots

S0 conhece D0=10, D1=20, total=30. Chegam 7 tokens relativos a D0; S1 passa a
D0=17, D1=20, total=37. A combinação `S0/D0 + S1/D1` continua retornando **30**,
com uma diferença aparente de **7** contra a união de S1. Não houve perda física
dos registros; foram comparados conjuntos de conhecimento distintos.

A versão do snapshot pertence ao contrato de consulta e precisa acompanhar o
fuso, a base temporal, a identidade e a população selecionada.

## Evidências

- `01_cumulative_complete.json`: cinco recebimentos, decisões, deltas, lacunas,
  deslocamento de alocação e todas as 61 alocações possíveis antes da lacuna.
- `02_revisioned_snapshots_complete.json`: todas as revisões e decisões.
- `03_mixed_basis_complete.json`: todos os 100 tokens e todas as composições.
- `04_mixed_snapshot_complete.json`: eventos e dois snapshots completos.
- `assertions_complete.json`: 22 verificações, valores observados e esperados.
- `summary.json`: ambiente, data/hora de execução, totais e hashes dos dados.
- `execution_receipt.json`: comando e saída observada da execução.

Esses testemunhos não estimam incidência de erro em produção, não reconstroem
telemetria ausente e não demonstram correção do writer, do banco ou da camada
de autenticação do DeerFlow.
