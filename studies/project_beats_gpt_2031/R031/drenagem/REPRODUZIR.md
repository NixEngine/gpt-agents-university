# Reprodução R031, drenagem

Execute a partir desta pasta. Os CSVs de referência em `gemini_original` e as fontes em `fontes` não são alterados.

```bash
node fontes/dreno_20h.mjs gemini_original/outputs > resultados/REPRODUCAO_CEDRO_JS.json
python analisar_drenagem_r031.py
node instrumentacao/dreno_20h_passos_r031.mjs gemini_original/outputs resultados/passos > resultados/REPRODUCAO_CEDRO_INSTRUMENTADA.json
python instrumentacao/verificar_passos.py
```

Node utilizado nesta rodada: v24.24.0. Os scripts Python usam somente a biblioteca padrão. A primeira execução testa os 15 campos escolhidos pela transcrição Cedro em cada um dos três casos. A instrumentação escreve três arquivos com 48.000 linhas de dados cada e repete o mesmo resumo. `INSTRUMENTACAO.diff` descreve as adições passivas ao código original, sem alteração das equações.

Os dois arquivos `fontes/dreno_20h.mjs` e `fontes/dreno_20h.mjs.js` contêm exatamente os mesmos 9.958 bytes recuperados. O primeiro conserva a extensão nativa para execução como módulo; o segundo conserva o nome da cópia local recebida.

## Dicionário da saída por passo

| Campo | Semântica |
|---|---|
| `case_id`, `k` | ID da configuração e índice zero-based do passo; não são IDs de tentativa de comunicação |
| `step_start_s`, `step_end_s` | k·dt e (k+1)·dt no relógio numérico do cenário; pequenos artefatos decimais de serialização FP64 são preservados |
| `outlet_increment_kg` | Massa transferida na saída nesse passo, em kg; não é kg/s |
| `collected_end_kg` | Massa coletada acumulada após o incremento |
| `min_open_begin_geometry` | Mínima fração aberta entre células quando a geometria foi avaliada no início do passo; não é o mínimo histórico |
| `ice_begin_kg`, `ice_end_kg` | Soma de gelo no dreno antes e depois da atualização do passo |
| `liquid_end_kg` | Soma de líquido no dreno ao fim do passo |
| `cavity_H_end_J` | Variável de energia/entalpia da cavidade do simulador; usa a referência energética do modelo |
| `pool_end_kg` | Massa no reservatório da cavidade no fim do passo |
| `generated_melt_end_kg` | Massa cumulativa produzida pelo derretimento no código |
| `outlet_or_wall_temp_end_C` | Temperatura do último líquido se sua massa supera o limiar do modelo; caso contrário temperatura da parede |
| `first95_k_sofar` | Primeiro índice que atingiu coleta≥95%; -1 enquanto não observado |
| `firstChoke_k_sofar` | Primeiro índice cuja geometria mínima foi <5%; -1 enquanto não observado |

Os campos `first95_k_sofar` e `firstChoke_k_sofar` são históricos até o passo atual. O primeiro carimba o evento em (k+1)·dt e o segundo em k·dt. A saída está em `resultados/passos`; ela foi produzida pela reexecução JavaScript R031 e não é uma série por passo recuperada da GPU X9 original.

## Ausências nos derivados normalizados

As 6.144 linhas de `EVENTOS_POR_CASO.csv` mantêm todas as combinações de 2.048 casos × três eventos. Os tempos não observados continuam vazios na coluna normalizada e -1 na coluna original. A última avaliação do evento é 2.400 s para fusão/coleta e 2.399,95 s para geometria. Células vazias dos campos de aquisição significam informação não registrada no corpus selecionado; não recebem valor zero.

`CASOS_NORMALIZADOS.csv` preserva todas as entradas e saídas do cenário e acrescenta explicitamente a classe de registro simulada, configuração temporal e campos desconhecidos. Não gera `attempt_id`, época ou carimbo de recebimento fictícios.

## Integridade

`MANIFESTO_SHA256.json` lista tamanho e SHA-256 dos arquivos desta frente, exceto ele próprio. `PROVENIENCIA.json` distingue os bytes originais, representações de documentos retornadas pelo conector, derivados e verificações. Se reproduzir arquivos, seus hashes podem variar por versão do runtime ou atualização dos recibos; preserve a edição recebida antes de reproduzir.
