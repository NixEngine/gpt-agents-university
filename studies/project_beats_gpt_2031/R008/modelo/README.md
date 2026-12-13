# W016 — Reserva emergencial e cápsula ativa

**1.411 cenários condicionais completos · R008 · 13/12/2026.**

O cálculo usa somente a biblioteca padrão do Python. Os parâmetros são hipóteses declaradas, sem associação a componentes comerciais. O modelo compara energia disponível, perda de fontes, custo de transição, manutenção da temperatura mínima e necessidade de rejeição no limite superior.

## Arquivos

| Arquivo | Função |
|---|---|
| `configuracao_w016.json` | Hipóteses, alocação nominal e grades |
| `estudo_reserva_emergencial.py` | Cálculo integral dos cenários |
| `W016_envelope_completo.csv` | 324 cenários da reserva de panturrilhas |
| `W016_saude_janela_completo.csv` | 216 cenários de capacidade, saúde e janela útil |
| `W016_casos_limite.csv` | Sete controles de fronteira |
| `W016_capsula_ativa_completo.csv` | 864 cenários dos pools de 20/100/200/220 Wh |
| `W016_resumo.json` | Contagens e cenários selecionados, sem excluir os CSVs completos |
| `verificar_w016_decimal.py` | Conferência aritmética independente com valores fixos e Decimal |
| `W016_verificacao_independente.json` | 28 verificações aritméticas e seis semânticas, todas satisfeitas |

A metodologia e as condições de interpretação estão em [metodologia_w016.md](../notas/metodologia_w016.md). As figuras e seu gerador estão em `../figuras/`.

## Executar

```bash
python estudo_reserva_emergencial.py
python verificar_w016_decimal.py
python ../figuras/figuras_w016.py
```

O último comando usa matplotlib somente para apresentação dos dados.

## Interpretação de colunas

`conditional_duration_h` é um quociente puramente energético sob as hipóteses. `thermal_screened_duration_h` exige também que o equilíbrio estacionário fique entre os limites hipotéticos de +5 e +45 °C, sem rejeição adicional ainda não especificada. Um campo vazio representa um resultado não definido ou não aceito nesse critério; não deve ser importado como zero ou infinito.

`minimum_heat_requirement_residual_w` confere a cobertura da demanda térmica mínima. O calor excedente, a temperatura de equilíbrio e a rejeição adicional necessária têm campos próprios. O critério de temperatura não modela transientes, temperaturas internas, resfriamento ativo nem fabricante específico.

Na grade adicional, o contador de módulos vale um para representar um **pool agregado de energia disponível**, conforme `module_count_interpretation`. Não representa um único módulo físico de 220 Wh. O cenário de 220 Wh soma os dois módulos de panturrilha e a reserva local de cápsula; a alocação nominal completa continua em 1.000 Wh.

Nenhuma linha demonstra que um modelo de IA específico funcione em 3 W ou 8 W. Para satisfazer o modo ativo pedido, essas cargas devem abranger a computação contínua necessária, estado em memória, percepção mínima, rádio, controle e demais auxiliares; a viabilidade funcional e elétrica precisa ser demonstrada na plataforma escolhida.
