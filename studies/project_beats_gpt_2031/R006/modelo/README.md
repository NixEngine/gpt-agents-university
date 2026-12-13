# Modelo reproduzível R006 — baterias da pelve e dos membros

Este modelo conserva **70 casos** de comparação algébrica. A configuração prioritária é uma bateria fixa na pelve e uma bateria completa em cada perna, com caminhos elétricos independentes. Todos os números de entrada são **hipóteses de estudo**, sem correspondência presumida com um robô, uma célula ou um conversor comercial.

## Reproduzir

Na raiz `GPT2031_R006`, execute:

```bash
python modelo/estudo_membros_bateria.py
```

O código usa apenas a biblioteca padrão do Python. Lê `configuracao.json`, regenera os seis CSVs e grava `verificacao_algebrica.json`. Não altera as outras rodadas.

## Conteúdo

| Arquivo | Conteúdo | Casos |
|---|---|---:|
| `W011_topologias_completo.csv` | Cinco topologias de dois módulos completos × quatro estados de disponibilidade | 20 |
| `W012_volume_completo.csv` | Três envelopes × três ocupações × três penalidades de serviço | 27 |
| `W013_caminho_ionico_completo.csv` | Três comprimentos de um meio iônico uniforme | 3 |
| `W014_inercia_geometrica.csv` | Uma massa pontual em duas distâncias ao mesmo eixo | 2 |
| `W015_reserva_pelve_completa.csv` | Três demandas de troca × três durações | 9 |
| `W015_ponte_capacitiva_completa.csv` | Três demandas × três intervalos hipotéticos sem fonte | 9 |

`configuracao.json` é o registro completo de parâmetros, unidades e hipóteses. `../notas/modelo_r006.md` explica as equações, os resultados e seus limites.

## Convenções que afetam a interpretação

- Os módulos de W011 contêm células completas, com ambos os terminais. O cálculo não transforma a perna inteira em um único eletrodo.
- Nos conversores independentes, o CSV deixa vazios a tensão e os Ah de um suposto pack agregado: há entradas separadas. A energia total continua sendo somável. `input_current_basis` indica se a corrente informada é a corrente física de um pack ou a soma diagnóstica de correntes de entradas separadas.
- `point_feasible_under_assumed_limits` significa apenas que o ponto atende aos limites **hipotéticos** de corrente e tensão registrados no JSON. Não é qualificação de potência, segurança, temperatura ou transiente de hardware.
- Retirada de módulo significa que o respectivo ramo já foi isolado. Curto-circuito, remoção sob corrente e correntes entre baterias não são simulados.
- O tempo `constant_parameter_energy_duration_h` de W011 divide energia nominal por potência constante na fonte ideal equivalente. Não representa autonomia de missão, desempenho no frio ou curva real de descarga.
- A fração utilizável de W015 é aplicada à energia nominal. Não foi obtida de uma curva de tensão versus estado de carga. Temperatura, envelhecimento e resistência interna da bateria pélvica não foram modelados.
- As verificações de conservação de potência e energia e de equivalência entre comparadores são verificações algébricas. Nenhum ensaio elétrico, térmico ou mecânico foi realizado.

## Proveniência dos números

Os valores de tensão, capacidade, resistência, corrente, volume, densidade energética, condutividade, massa, rendimento e tempo são hipóteses deliberadas do estudo. Nenhum deles foi extraído de uma ficha comercial para dimensionar uma perna real. As fontes primárias consultadas para a arquitetura e a distinção eletroquímica são tratadas nas notas companheiras `../notas/eletroquimica_estrutural.md` e `../notas/modularidade_publica.md`; seus resultados experimentais não foram inseridos silenciosamente neste modelo.
