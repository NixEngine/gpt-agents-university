# W003 — Resumo numérico

Todos os valores são condicionais às hipóteses de configuracao_w003.json. Ver README.md para fronteiras, fontes e limitações.

## Caso base: seis zonas, 0,5 mm de gelo a −10 °C, h=30, pulso de 180 s

| Agenda | Alimentação | Aquecedor W | Aquecedor Wh/ciclo | Pico da bateria W | Saldo médio W | Orçamento satisfeito |
|---|---|---:|---:|---:|---:|---|
| sequencial_1 | P2_H6_V10 | 13.367 | 4.010 | 11.542 | -1.559 | True |
| sequencial_1 | P4_compute_recuperado | 10.033 | 3.010 | 18.209 | -10.559 | False |
| sequencial_1 | P5_compute_sem_caminho | 13.367 | 4.010 | 21.542 | -11.559 | False |
| simultaneo_6 | P2_H6_V10 | 80.199 | 4.010 | 78.375 | -1.313 | False |
| simultaneo_6 | P4_compute_recuperado | 76.866 | 3.843 | 85.042 | -11.146 | False |
| simultaneo_6 | P5_compute_sem_caminho | 80.199 | 4.010 | 88.375 | -11.313 | False |

O saldo médio inclui uma repetição por hora. Orçamento satisfeito não demonstra desprendimento do gelo nem sustenta indefinidamente um saldo médio negativo.

## Fontes térmicas maiores, separadas

O ADENDO_FONTES_TERMICAS.md e seus dois CSVs mostram eletrônica e perdas do powertrain com alocação por temperatura. F1: 22,8 W recuperáveis, 26,47 W a rejeitar e 93,71 W elétricos adicionais requeridos da bateria/fonte externa. F2: 58 W recuperáveis, 80,97 W a rejeitar e 315,21 W elétricos adicionais. Em ambos a zona térmica de 12,03 W é atendida sob as hipóteses; trabalho mecânico exportado permanece separado.

## Verificação

- 96 cenários principais e três sensibilidades; 384 fases.
- Resíduo térmico máximo: 1,42e−15 Wh. Resíduo elétrico máximo: 5,33e−15 Wh.
- 62 transições verificadas; observações críticas ausentes/expiradas restringem o módulo.
- Duas fontes térmicas adicionais por caso fecham o balanço de potência sem alocação duplicada.
- Cópia W001 verificada por SHA-256; R002 não foi reescrito.
