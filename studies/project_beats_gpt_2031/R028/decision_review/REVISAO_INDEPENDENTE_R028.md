# R028 — revisão independente do contrato de decisão

## Resultado

O alvo final `decision_contract.py`, SHA256 `249b66f91c64cabee85318e6d43447c50c0ac49d52a86313c155826e1c151e95`, passou **55/55 verificações em seis grupos** nesta revisão. A primeira versão passou 54/55, com uma falha de descrição do conjunto de políticas. A contraprova, o alvo inicial e suas saídas permanecem preservados. O produtor aplicou uma correção de uma linha; nenhum arquivo do produtor foi alterado pelo revisor.

## Achado corrigido

Ao pedir uma revisão com `(Q,M,A)` para uma decisão que declarava `(A,M,Q)`, a versão inicial marcava `expanded_feasible_set=true`. Os membros eram os mesmos; só havia mudança de ordem. O risco e o gap permaneciam corretos, mas o registro dizia que a análise tinha ampliado o conjunto de ações.

A contraprova está em `COUNTEREXAMPLE_REORDER.json`. A comparação passou de desigualdade entre tuplas para desigualdade entre os mapas já validados de ID para política. A lista continua preservada na revisão, enquanto a flag agora descreve uma expansão efetiva. O mesmo auditor passou na versão corrigida. A preservação dessa falha importa porque uma mudança de metadados pode alterar a interpretação de uma revisão mesmo sem mudar os números.

## Método e grupos

O auditor importa o módulo sob exame para exercer sua API, sem executar o roteiro do produtor. Os riscos esperados foram calculados independentemente por inclusão-exclusão e soma dos estados conjuntos R395/R396: 105 células, com cinco pesos q e 21 valores de t. Esse conjunto constitui uma verificação agrupada; não é contado como 105 experiências físicas.

1. **Contrato numérico:** 19 verificações, incluindo a reconstrução das 105 células e critérios em três domínios. Os máximos esperados usam os endpoints e a quebra do risco de Bayes. Risco absoluto, excesso ao oráculo e critério de seleção continuam distinguíveis.
2. **Corte e identidade:** sete verificações. Evidência ainda não disponível ou recebida foi recusada; chegada exatamente no corte foi aceita. Contexto e destinatário incompatíveis foram recusados, assim como modelo ou perda posteriores ao corte.
3. **Políticas e objetivo:** cinco verificações. A reordenação agora não vira expansão; uma expansão efetiva é indicada. Substituir uma política mantendo o mesmo ID ou remover uma política original é recusado. A auditoria com outro objetivo deixa intacto o gap original.
4. **Aplicação e revisão:** oito verificações. Palavra corrente e desfecho não entram na seleção da política fixa; aplicação determinística exatamente no prazo é permitida e aplicação posterior é recusada. A mistura não recebe amostrador implícito. Uma perda realizada de 1 pode coexistir com risco de 0,10 e gap original zero; conhecimento posterior de t produz seu excesso ao oráculo em campo separado. Um sinal fora do conjunto admitido não recebe extrapolação oracular.
5. **Integração do recibo R027:** 11 verificações específicas desta ligação. Foram avaliados intervalo que cruza o prazo, limite superior exatamente no prazo, intervalo inteiramente tardio e contador sem histórico. Recibo alterado por cópia, recibo de outra instância, revisão antes do corte do recibo, referência temporal incompatível, vínculo com outra decisão, destinatário errado e conclusão inteiramente anterior ao compromisso foram recusados. Indeterminação conserva ausência de autoridade.
6. **Preservação e exportação:** cinco verificações. A decisão é imutável pela API usada; ID duplicado e consulta com objetivo incompatível são recusados. O prefixo original do journal permanece byte a byte igual após as revisões. Todos os hashes dos 20 registros do ensaio independente foram recalculados pela serialização canônica e SHA256.

As saídas inicial e final ficam em diretórios separados. `PROBES.jsonl` preserva cada verificação, inclusive entradas e resultados pertinentes; `JOURNAL.jsonl` contém os registros construídos pelo auditor. Os 55 casos finais não são somados aos 55 iniciais ou aos grupos do produtor para inflar uma contagem de validações independentes.

## Escopo confirmado

A API avalia decisões de um modelo sintético com curvas R396, perda simétrica 0–1 e políticas fixas declaradas. O comparador ex ante não escolhe uma política diferente depois de conhecer cada t; a comparação informada continua rotulada como oracular. Um gap zero é condicionado ao objetivo, conjunto de leis e políticas admitidas, e não demonstra suficiência desses conjuntos.

`certificate()` recupera uma demonstração histórica condicional. Ela não promete validade física atual. Por isso, conservar o certificado anterior após uma revisão que declara inaplicabilidade não é, neste contrato, reautorizar controle. A execução oferecida é uma aplicação determinística no modelo e não envia comandos físicos.

Os timestamps, divulgações de parâmetro e referências de observação são declarações. Esta revisão não autenticou instrumentos ou conhecimento oculto do chamador. A imutabilidade é lógica na API, sem resistência alegada contra edição deliberada de atributos privados ou do ambiente de execução. A revisão do prazo se restringiu à integração usada na R028; não repetiu a auditoria completa da R027.

## Autoria e continuidade

A dedução de R395/R396 continua creditada à Coordenação GPT; o ciclo antes/durante/depois vem de Júnior e dos arquivos fornecidos; o produtor R028 é do subagente de contrato de relógios/decisão da GPT.2031. Esta revisão foi realizada pelo subagente `coordination_r396` com expectativas próprias. Não houve publicação externa por este revisor.

Não permanecem defeitos confirmados abertos nos requisitos examinados. Extensões a outras perdas, aprendizagem de t, controladores físicos ou políticas aleatórias executáveis exigem novos contratos.
