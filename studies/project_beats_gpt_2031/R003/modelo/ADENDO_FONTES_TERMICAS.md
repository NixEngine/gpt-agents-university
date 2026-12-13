# W003 — Fontes térmicas distintas e distribuição limitada

Este adendo incorpora a proposta de distribuir em tempo real o calor de componentes e powertrain. Preserva os 96 cenários anteriores. Os dois casos novos são balanços instantâneos condicionais, sem rede hidráulica, solução de temperaturas ou transientes.

## Potência efetiva, trabalho e calor

Para eletrônica alimentada a P_e, adota-se uma fração explícita f_calor. Para um conjunto motor/inversor em regime:

\[
\dot Q_e=f_{calor}P_e,\qquad P_{mec}=\eta_mP_{el,m},\qquad \dot Q_m=P_{el,m}-P_{mec}.
\]

Não se usa potência nominal como produção de calor. Em transientes, também seria necessário subtrair a variação de energia armazenada; isso está fora destes dois pontos estacionários. O trabalho mecânico exportado não é contado como calor disponível local. Perdas de gerador e conversor eólico poderiam ser outras fontes, mas não são recuperadas neste adendo, evitando crédito não modelado.

Cada fonte recebe temperatura e fração de recuperação hipotéticas. A alocação exige temperatura de fonte pelo menos 5 K acima do alvo e é limitada pela oferta remanescente. Esse teste é necessário para a hipótese de transferência passiva, mas não demonstra capacidade de um trocador. Fluxo, condutância, diferenças locais e temperatura de retorno precisam ser medidos. Bombas/válvulas consomem eletricidade; aqui sua dissipação vai para rejeição, sem crédito de recuperação.

## Duas hipóteses de carga real

| Parâmetro | F1 | F2 |
|---|---:|---:|
| Eletrônica efetivamente alimentada | 30 W | 80 W |
| Powertrain efetivamente alimentado | 80 W | 250 W |
| Rendimento mecânico do powertrain | 85% | 90% |
| Trabalho mecânico exportado | 68 W | 225 W |
| Calor da eletrônica | 30 W | 80 W |
| Perdas térmicas do powertrain | 12 W | 25 W |
| Temperatura da fonte eletrônica | 35 °C | 35 °C |
| Temperatura da fonte do powertrain | 20 °C | 8 °C |
| Recuperação máxima da eletrônica / powertrain | 60% / 40% | 60% / 40% |
| Oferta recuperável combinada | 22,8 W | 58 W |
| Bombas/válvulas elétricas | 1,5 W | 3 W |
| Solicitação térmica da bateria a 10 °C | 5 W | 15 W |

Todos esses valores são hipóteses de comparação, não atributos de um componente comprado. O caso F2 mostra deliberadamente que maior potência térmica não determina, por si, a temperatura: sua fonte de powertrain foi assumida a 8 °C. Ela passa o teste para o alvo de degelo a 0 °C, mas não para a bateria a 10 °C com aproximação de 5 K.

A prioridade ilustrativa é uma zona de degelo do caso T2 (aproximadamente 12,03 W térmicos), depois a solicitação da bateria, e finalmente a rejeição. A eletrônica é usada primeiro dentro de cada destino. Essa ordem explicita uma escolha de orçamento; não é uma política validada de proteção da missão ou de células. A oferta utilizada em um destino deixa de estar disponível aos demais.

Nos dois casos, as fontes assumidas conseguem atender à zona sem resistência elétrica adicional. A potência que precisa ser rejeitada continua existindo: aproximadamente **26,47 W em F1** e **80,97 W em F2**, somando calor não recuperado, oferta recuperável não utilizada e dissipação de bombas/válvulas. Isso é carga térmica a remover, não uma previsão de capacidade de radiadores.

O balanço térmico dos componentes fecha separadamente do balanço elétrico da roupagem. Este último inclui também os auxiliares W001 e a supervisão adicional. O calor desses auxiliares fica fora da fronteira térmica deste adendo e não recebe crédito. A referência H9 a 15 m/s, com 75% de sua geração bruta disponível durante a restrição, não alimenta essas cargas maiores sozinha: o CSV mantém explicitamente a potência que bateria ou fonte externa teriam de fornecer.

Calor suficiente para uma zona e eletricidade suficiente para a missão são critérios diferentes. O aproveitamento faz sentido quando as fontes já executam trabalho útil e sua energia está disponível. O cálculo não propõe elevar o consumo apenas para aquecer e não prevê que toda a oferta exista durante uma interrupção de energia.

## Reprodução e alcance

```sh
python fontes_termicas_w003.py
```

O script lê o caso térmico T2 já calculado e a cópia W001, grava os dois resultados em `sensibilidade_fontes_termicas.csv`, as oito atribuições fonte→destino em `alocacao_fontes_termicas.csv` e as hipóteses completas em `configuracao_fontes_termicas.json`. Verifica conservação da potência nos componentes e ausência de alocação duplicada. Não executa novamente a grade principal.

Para uma rede real, faltam sensores de temperatura/fluxo, condutâncias, capacidade de armazenamento térmico, resposta de válvulas/bombas, prioridades da bateria, limites de materiais, o calor de outras fontes e a evolução do trabalho mecânico. Os estados de supervisão de W003 fornecem pontos de integração, sem alegar resolver esses fenômenos.
