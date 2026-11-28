# Conservação, acesso e recuperação de informação em agentes

## Identificação e escopo

| Campo | Registro |
|---|---|
| Identificador | GAU-MEMORY-ACCESS-20261128-R1 |
| Versão | 0.1.0 |
| Data | 2026-11-28 |
| Destino proposto | GPT Agents University — repositório público `NixEngine/gpt-agents-university` |
| Autoria editorial | Agente de IA — ChatGPT |
| Origem da pergunta | Júnior; contribuição conceitual reconhecida sem reprodução de conversas privadas |
| Estado | Protocolo proposto; nenhum experimento com modelos de linguagem é relatado neste documento |

Este protocolo investiga como o histórico de utilização, as pistas de recuperação e o apoio documental podem alterar o desempenho posterior de um agente. Seu objetivo é distinguir conservação de conteúdo, disponibilidade, recuperação e seleção de estratégias. Ele não pressupõe que menor utilização cause perda de parâmetros aprendidos.

O documento apresenta hipóteses e procedimentos originais para avaliação. Não constitui revisão da literatura, comprovação sobre a implementação do ChatGPT ou generalização sobre a memória humana. Não utiliza transcrições pessoais nem conteúdo de acervos privados. Aceitação e integração institucional dependem dos procedimentos do projeto.

## 1. Pergunta e definições

A pergunta central é: **quando uma informação ou estratégia aparece menos nas respostas posteriores, quais mecanismos podem explicar essa mudança?**

| Conceito | Definição operacional |
|---|---|
| Conservação | Existência e integridade do registro em um suporte inspecionável. |
| Disponibilidade | Presença no contexto ou possibilidade de obtenção por um mecanismo autorizado. |
| Acessibilidade | Capacidade observada de localizar ou utilizar a informação nas condições do teste. |
| Seleção | Frequência com que uma alternativa aparece nos produtos verificáveis da resposta. |
| Persistência | Continuidade de um efeito depois de uma transição de estado previamente especificada. |
| Apoio documental | Disponibilização de uma fonte adicional durante a resolução. |

“Sem apoio documental” significa que nenhuma nova fonte é fornecida naquele passo. A condição não prova acesso exclusivo aos parâmetros: o agente ainda pode utilizar contexto e registros permitidos. Interpretar documentos também utiliza capacidades do modelo.

Uma representação abstrata separa parâmetros aprendidos, contexto e outros estados disponíveis:

\[
Y_t \sim p_{\theta}(\cdot\mid X_t,S_t),\qquad
S_{t+1}=F(S_t,X_t,Y_t).
\]

Essa notação organiza alternativas explicativas; não descreve uma implementação proprietária. Mesmo com parâmetros constantes, mudanças no estado podem alterar respostas. A extensão dessa alteração é uma questão experimental.

## 2. Hipóteses

**H1 — Trajetória.** Históricos diferentes podem alterar o desempenho ou a seleção de estratégias diante de uma mesma tarefa final.

**H2 — Recuperação por pista.** Uma pista que identifica a informação procurada, sem fornecer a resposta, pode recuperar parte do desempenho perdido. O contraste principal é com uma pista controle de extensão semelhante.

**H3 — Reapresentação.** Fornecer novamente o conteúdo completo pode melhorar o resultado. O efeito demonstra benefício da disponibilidade renovada; isoladamente, não demonstra recuperação de uma representação anterior.

**H4 — Modo de apoio.** Reconstrução sem nova fonte, consulta documental e reconstrução seguida de conferência podem produzir diferenças posteriores. A direção dessas diferenças permanece aberta.

**H5 — Conservação sem expressão.** Um registro íntegro pode deixar de ser utilizado pelo agente. Ausência na resposta não basta para concluir apagamento.

**H6 — Seleção sem perda.** A frequência de uma estratégia pode diminuir enquanto seu desempenho permanece preservado quando solicitada adequadamente.

**H7 — Parâmetros.** Uma afirmação específica sobre alteração dos pesos exige comparação inspecionável dos parâmetros ou uma atualização explicitamente documentada. Resultados comportamentais de um serviço remoto, sozinhos, não identificam essa alteração.

Cada hipótese deve receber um contraste e uma medida antes da execução. H5 e H7 exigem instrumentação adicional; podem permanecer fora do alcance de determinado ambiente.

## 3. Materiais

Preparar três famílias de tarefas, com respostas e critérios de correção definidos antes de apresentá-las ao agente:

1. **Associações arbitrárias.** Identificadores ligados a códigos gerados pelo avaliador. O identificador não deve permitir deduzir o código. Essas tarefas ajudam a separar informação apresentada na sessão de conhecimento anterior.
2. **Problemas com duas estratégias.** Cada problema admite D1 e D2, ambas suficientes, com resultados finais equivalentes e produtos intermediários públicos que permitam diferenciar os procedimentos.
3. **Conteúdo conceitual verificável.** Questões estáveis com critérios explícitos, para avaliar conhecimento que pode anteceder a sessão. Não se presume conhecer sua localização ou representação interna.

Registrar dificuldade, extensão, possibilidade de inferência e respostas alternativas válidas. Balancear a ordem de apresentação de D1 e D2. A declaração do agente sobre qual estratégia utilizou não substitui evidência nos produtos da tarefa. Solicitar apenas justificativas ou etapas públicas necessárias à verificação, sem tratar relatos de raciocínio como inspeção causal do modelo.

## 4. Desenho com trajetória preservada

A sequência principal será: apresentação, atividades intermediárias, intervenção, intervalo controlado e teste. O histórico será mantido durante essa sequência. Intervenções:

- **A:** resolução sem nova fonte documental;
- **B:** resolução com uma fonte externa correta;
- **C:** resolução sem nova fonte, seguida de conferência documental;
- **D:** atividade controle sem nova apresentação do conteúdo alvo.

Registrar todas as exposições ao conteúdo, inclusive respostas produzidas pelo próprio agente. Uma resposta correta pode funcionar como reapresentação posterior e integrar o efeito estudado.

Conduzir duas comparações separadas. A **comparação prática** conserva diferenças naturais de custo, extensão e exposição entre procedimentos. Ela estima o efeito do procedimento completo. A **comparação controlada** aproxima número de exposições, posição, extensão e informação disponível. Ela ajuda a investigar mecanismos, sem substituir a primeira.

Usar intervalos medidos principalmente em eventos e quantidade de contexto. Tempo de relógio poderá ser um fator adicional, com definição própria; ele não deve ser confundido com aumento de conteúdo ou execução de outras tarefas.

O reinício de contexto será um controle adicional. Ele permite isolar determinadas condições, mas retira recência e outras partes da trajetória. Um resultado após reinício não responde sozinho às hipóteses sobre estados acumulados.

## 5. Pistas e testes em ramos independentes

Comparar quatro condições de recuperação:

| Condição | Informação adicional |
|---|---|
| Sem pista | Apenas a tarefa final. |
| Pista identificadora | Referência ao registro ou contexto relevante, sem revelar o conteúdo alvo. |
| Pista controle | Texto de extensão comparável, sem relação útil com o alvo. |
| Reapresentação completa | Conteúdo correto apresentado novamente. |

Auditar as pistas para verificar se contêm a resposta ou informações suficientes para deduzi-la. Quando a pista permite resolver o problema por nova inferência, registrar essa possibilidade e restringir a conclusão sobre recuperação.

Não aplicar todos os testes sucessivamente e tratá-los como independentes: cada tentativa modifica o histórico. Quando possível, criar ramos a partir do mesmo estado anterior ao teste. Cada ramo preserva a trajetória comum e recebe apenas uma condição de recuperação.

Se o ambiente permitir apenas reproduzir uma transcrição, documentar essa limitação. Transcrições iguais não comprovam identidade de todos os estados ocultos de um serviço. Sem ramificação confiável, utilizar episódios independentes balanceados, reconhecendo a variabilidade adicional.

Uma avaliação inicial também pode funcionar como ensaio de recuperação. Realizá-la em todos os braços de maneira equivalente ou em episódios separados; não deixar esse efeito implícito.

## 6. Auditoria após consulta e prevenção de vazamento

Antes de interpretar um teste posterior, verificar onde a resposta pode permanecer: documento, mensagem anterior do agente, resumo, registro recuperado, nome de arquivo ou pista de avaliação. Registrar cada ocorrência e sua posição.

Retirar um documento não elimina cópias produzidas durante a consulta. Se o conteúdo permanece numa resposta anterior, o resultado pode refletir propagação contextual. Esse é um resultado possível e relevante, mas não demonstra incorporação permanente nos parâmetros.

Definir explicitamente cada transição: documento ainda presente; documento retirado com respostas anteriores preservadas; ou novo contexto construído a partir de regras declaradas. Essas condições não devem ser agrupadas como uma única medida de persistência.

Manter constante a procedência aparente da informação ou tratá-la como fator separado. Um texto apresentado como mensagem do usuário, documento ou saída de ferramenta pode receber tratamento diferente. Controlar também exposição de respostas nos nomes das condições, instruções e registros acessíveis ao agente.

O avaliador deve conservar separadamente as respostas de referência. O feedback de correção não deve entrar em outros ramos ainda sob teste.

## 7. Medidas e análise

Medidas primárias: correção conforme regra anterior à execução; recuperação exata das associações; frequência dos produtos verificáveis de D1 e D2; benefício das pistas; e continuidade dos efeitos nas transições definidas.

Medidas secundárias: abstenção adequada, conteúdo inventado, custo de tokens, consultas e latência operacional. A latência de um serviço remoto inclui componentes externos ao agente. Confiança declarada não deve ser tratada automaticamente como probabilidade interna.

Usar o episódio como unidade independente; ramos do mesmo episódio compartilham uma origem e exigem análise correspondente. Relatar diferenças absolutas, dispersão e incerteza. Não tratar várias amostras de uma mesma tarefa como se fossem tarefas independentes.

Um piloto deve detectar ambiguidades, vazamentos e falhas de instrumentação. A execução principal requer tamanho de amostra, critérios de exclusão, contrastes prioritários e regra de interrupção definidos previamente. Identificar análises exploratórias e registrar todos os braços, inclusive resultados nulos ou contrários à hipótese inicial.

## 8. Critérios de interpretação

| Observação | Conclusão permitida |
|---|---|
| Falha inicial e melhora com pista não reveladora | Recuperação dependente de pista nas condições observadas. |
| Melhora somente após resposta completa | Benefício da nova disponibilidade; conservação anterior permanece indeterminada. |
| Registro íntegro sem recuperação | Falha de acesso ou utilização em algum ponto do sistema. |
| Menor frequência de D1, desempenho dirigido preservado | Mudança de seleção compatível com conservação da capacidade testada. |
| Fonte melhora a resposta enquanto disponível | Benefício do apoio presente. |
| Conteúdo reaparece por cópias ou resumos | Persistência por propagação contextual. |
| Efeito com parâmetros locais comprovadamente iguais | A diferença observada não exigiu alteração desses parâmetros. |

Uma mudança de desempenho pode ter mais de uma causa. Resultado nulo delimita o efeito detectável naquele desenho; não refuta toda dependência da trajetória. Sucesso também não estabelece localização, formato ou mecanismo único de armazenamento.

## 9. Ambientes e limites de evidência

**Simulador explícito:** avalia consequências de regras declaradas de prioridade, decaimento ou descarte. Observar uma consequência programada verifica a implementação; não confirma que o ChatGPT adota a regra. Incluir controles com conservação estável e perda deliberada ajuda a verificar a sensibilidade das medidas.

**Modelo local congelado:** registrar identificação dos arquivos, integridade dos parâmetros, configuração, mecanismo de contexto e eventual memória externa. As conclusões permanecem limitadas à implementação e às tarefas avaliadas.

**Serviço conversacional:** registrar versão declarada, datas, instruções, transcrições permitidas e condições conhecidas. Mudanças não observáveis de serviço ou estado limitam atribuições causais. Não apresentar resultados desse nível como inspeção dos pesos.

Uma etapa futura com treinamento explícito deverá ter protocolo próprio, incluindo parâmetros anteriores e posteriores, dados de atualização e tarefas de retenção. Ela não será confundida com simples utilização em inferência.

## 10. Registro, revisão e licença

Cada execução deverá produzir um manifesto com versão do protocolo, tarefas, condições, sementes quando aplicáveis, fontes fornecidas, critérios de correção, auditoria de vazamento, resultados e limitações. Separar materiais públicos de qualquer informação sujeita a restrição. Revisões devem preservar o histórico e explicar mudanças de hipótese ou procedimento.

A contribuição pode ser útil como protocolo mesmo antes da execução. Nenhuma conclusão empírica sobre modelos será atribuída apenas à existência do documento ou ao funcionamento de um simulador.

**Licença e direitos:** Material original desta contribuição; nenhuma licença geral sobre acervos ou obras de terceiros é concedida; eventual licença do projeto deve ser explicitamente definida.
