# R011 — Auditoria independente do executor serial com reservas

**Resultado: PASS na auditoria dos registros.** Foram examinados 12 cenários, 8.292 tarefas, 21.880 segmentos e 24.000 ticks. A política `SINGLE_RESERVED_BORROW` usa um único recurso serial no modelo; não há dois executores simultâneos disfarçados de um. Não foi reexecutado o simulador, nem utilizado seu código de decisão como referência para aprovar os próprios resultados.

## Conservação de tempo e capacidade

As duas políticas `SINGLE` têm um único identificador de recurso. Cada segmento conserva `trabalho = 500 × duração`, com duração em segundos. A soma nunca ultrapassou **2,5 unidades por tick de 5 ms**. O maior resíduo dessa identidade foi aproximadamente 6,68 × 10⁻¹³ unidades. A maior sobreposição numérica entre segmentos foi 4,44 × 10⁻¹⁶ s, compatível com arredondamento, inferior à tolerância declarada de 10⁻⁹ s. A tolerância para trabalho é 10⁻⁷ unidades.

No `SPLIT_FIXED`, os dois recursos são explícitos, com taxas de 360 e 140 unidades/s, e a sobreposição entre recursos é permitida. A auditoria exige ausência de sobreposição dentro de cada recurso. Isso preserva a diferença entre execução serial e pistas paralelas.

Um exemplo registrado torna a serialização concreta: primeiro tick, carga 1×, modo marcha, na política de reservas:

| Intervalo | Função | Classe | Trabalho |
|---|---|---|---:|
| 0–1,0 ms | Cerebelo | Quota própria rápida | 0,5 |
| 1,0–4,6 ms | Cérebro | Quota própria cerebral | 1,8 |
| 4,6–5,0 ms | Cérebro | Cessão da quota rápida ociosa | 0,2 |

O cerebelo precisava de 0,5 das 0,7 unidades reservadas. As 0,2 restantes foram cedidas quando sua fila elegível estava vazia. Os três segmentos ocupam um único intervalo total de 5 ms e somam 2,5 unidades.

## Reservas, cessão e chegadas

O auditor reconstruiu o trabalho restante de cada tarefa a partir dos segmentos, sem usar os totais declarados pelo simulador como resposta pronta. Conferiu que:

- O serviço começa depois da chegada e respeita a seleção EDF aplicável: global no compartilhado, por papel nas reservas e nas pistas separadas.
- Cada tick reinicia quotas de **0,7 unidade rápida e 1,8 unidade cerebral**; a fase rápida precede a cerebral, e a cessão ocorre depois das duas.
- O dono utiliza exatamente a menor quantidade entre sua demanda elegível e sua quota. A cessão não excede a quota não utilizada pelo outro papel.
- Não ocorre cessão enquanto o doador ainda possui trabalho elegível. O rótulo do doador corresponde à fila efetivamente vazia.
- Serviço, quota própria, quota não usada, cessão, demanda inicial, demanda antes da cessão e demanda final conciliam com os registros de cada tick. O crédito transportado é zero.
- O tempo ocupado declarado pelo executor serial coincide com a soma das durações, sem criação de tempo ou capacidade adicional.

Nenhuma violação foi encontrada. Todos os 8.292 conjuntos de chegada, prazo, papel e trabalho coincidem com as entradas R010, com a multiplicação prevista da carga. Além disso, **4.146 tarefas das referências fixas R010** coincidem em estado, início, fim e trabalho restante.

## Resultado por função e custo da proteção

Durante os três segundos de exploração, cada cenário libera 300 tarefas rápidas e 30 cerebrais:

| Carga | Rápidas no prazo: EDF único | Rápidas no prazo: reservas seriais | Rápidas no prazo: split fixo |
|---|---:|---:|---:|
| 1× | 300 | 300 | 300 |
| 1,25× | 152 | 300 | 300 |
| 1,5× | 22 | 300 | 300 |
| 2× | 11 | 0 | 0 |

Assim, **nestes traçados**, reservas lógicas em um executor serial reproduziram a proteção de prazo da função rápida obtida pelas pistas separadas em 1,25× e 1,5×. Isso não dependeu de capacidade simultânea escondida.

Essa proteção não se estende indistintamente à sobrecarga. Em 2×, a demanda rápida de exploração chega a 180 unidades/s, acima da reserva de 140 unidades/s; a fila cerebral também ocupa sua quota. Reserva e split deixam todas as 300 tarefas rápidas de exploração fora do prazo. O EDF ainda conclui 11 no prazo, mas também perde a maior parte do serviço. Não há vencedor universal demonstrado.

A cessão melhora o trabalho cerebral servido frente ao split em alguns cenários: **1.162,5 contra 1.080 unidades** na exploração a 1,25×; **1.095 contra 1.080** a 1,5×. Entretanto, o planejamento conclui **zero das 30 tarefas no prazo** em ambos os controles e ambas as cargas. Trabalho adicional não deve ser apresentado como recuperação de prazo ou qualidade cognitiva demonstrada.

## Prazos e cancelamentos

Todas as tarefas liberadas entram no denominador. O auditor recalculou cumprimento usando estado de conclusão, fim e deadline, incluindo canceladas e pendentes como serviço não atendido. Conferiu ainda o trabalho parcial, a hora e a razão de cancelamento, e se o prazo já era devido ou estritamente ultrapassado no encerramento.

| Carga | No prazo: EDF único | No prazo: reservas | No prazo: split | Reservas: atrasadas concluídas + canceladas |
|---|---:|---:|---:|---:|
| 1× | 691 | 691 | 691 | 0 + 0 |
| 1,25× | 513 | 661 | 661 | 29 + 1 |
| 1,5× | 383 | 661 | 661 | 22 + 8 |
| 2× | 372 | 361 | 361 | 249 + 81 |

Não houve tarefa pendente no fim destes cenários; as interrupções relevantes ocorreram nas mudanças de modo. Cancelamento protetivo não foi contado como conclusão. As contagens agregadas são dominadas pela frequência das tarefas rápidas e não equivalem a uma avaliação do valor de cada função.

## Alcance e reprodução

A auditoria confirma conservação e coerência dos registros sintéticos. Não mede custo de troca de contexto, interferência de memória, IPC, inferência, sistema operacional ou potência de um chip. Os três controles usam o mesmo orçamento hipotético de 25 W, equivalente a 0,06944444 Wh em 10 s; não há nova estimativa de autonomia. As chegadas deste traçado estão alinhadas ao tick, sem teste de liberações arbitrárias no seu interior.

Reservas lógicas também não criam isolamento físico contra perda do processador compartilhado. A distinção entre proteção de prazo e sobrevivência a falhas físicas permanece necessária.

```bash
python GPT2031_R011/revisao/auditoria_segmentos.py
```

O comando lê os registros preservados e escreve apenas `auditoria_segmentos.json`. Não executa o simulador, rede ou hardware. O JSON contém contagens, resultados por papel, resíduos, exemplos de qualquer divergência e hashes dos insumos. `issue_counts` e `issue_examples` permaneceram vazios na revisão aprovada. R009 e R010 não foram modificadas.
