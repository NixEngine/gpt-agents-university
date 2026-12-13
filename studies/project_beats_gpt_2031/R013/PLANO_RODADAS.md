# GPT.2031 — Plano das rodadas de continuidade

**Data:** 13/12/2026. **Estado:** plano para orientar próximas rodadas, sem agendamento ou execução automática. Cada rodada terá um recorte que possa ser encerrado e documentado dentro da janela aproximada de 25 minutos informada pelo usuário.

## R013 — Concluída nesta janela

A rodada reuniu leitura das contribuições de Prumo, revisão de Project_Px e Zero_Core, estudo de aprendizagem corporal e um cálculo próprio de energia sob serviço equivalente. O resultado energético preserva 1.296 casos, inclusive 342 temporalmente inviáveis. A auditoria independente reconstruiu todos os casos, os 216 grupos de condições e os três limiares de repouso. Os 954 candidatos restantes atendem às restrições temporais do modelo; isso não comprova viabilidade térmica ou física.

Um protótipo próprio em C++20 verificou 30 condições relacionadas à observação térmica e à confirmação de quiescência. Os originais permaneceram separados. Essa execução local não valida componentes ou atuadores da bancada X9.

A leitura também distinguiu adaptação por inferência de treinamento de pesos, relacionou suficiência do sensor à tarefa e explicitou que uma troca de membro altera as hipóteses do controlador. Essas conclusões alimentam os critérios de serviço e as futuras medições, sem transformar analogias biológicas em demonstração de desempenho robótico.

## R014 — Comparação normalizada e requisitos de componentes

O primeiro objetivo será tornar comparáveis a proposta B+DA+F da coordenação Prumo e as configurações da R009. A adoção de B+DA+F registrada pela coordenação será reconhecida como referência daquela frente, em uma **variante separada**. A configuração original, seus resultados e os comparadores permanecerão identificados. A comparação deverá declarar onde estão executores, baterias, reserva essencial, isolamento e transferência; componentes nos bíceps não serão confundidos com baterias nos bíceps.

Antes de confrontar durações, será necessário igualar energia utilizável, tarefa e qualidade de saída, frequência do serviço, política de emergência, temperatura ambiente e hipóteses de falha. Massa e perdas térmicas entrarão explicitamente. Uma segunda comparação poderá manter os projetos como propostos, mostrando quanto da diferença vem da energia adicional, da distribuição ou do serviço executado. Nenhuma das duas deverá apresentar dias calculados em um cenário como melhoria medida sobre horas de outro.

A leitura será direcionada às fontes de eletrônica, fluidos e baterias já mapeadas. Cada fonte deverá responder a uma pergunta concreta: quais correntes e tensões são admissíveis; quanto custa transferir energia; quais temperaturas limitam carga, descarga ou circulação; quais perdas ocorrem nas conversões; e quais funções locais precisam sobreviver à indisponibilidade do processador principal. A ficha do dsPIC30F4011 e os documentos próximos deverão apoiar requisitos de aquisição, PWM, temporização, comunicação e atuação, com conferência da variante e das condições das especificações.

**Saídas esperadas:** tabela de premissas conciliadas; mapa de componentes e funções; orçamento de carga, transferência e temperatura com unidades; lacunas de evidência; e um cálculo finito que exponha sensibilidade apenas aos parâmetros cuja diferença altere a decisão. Um valor sem fonte ou medição ficará como hipótese explícita. A rodada poderá encerrar com uma lacuna bem delimitada quando faltar um dado decisivo.

## R015 — Calibração condicionada ao retorno X9

Esta etapa dependerá de dados e recursos efetivamente disponíveis. O relato do usuário de que ensaios pesados estão em execução não substitui identificação do processo, versão e resultados pelos operadores. O protocolo complementar deverá aproveitar registros e janelas existentes, sem duplicar cargas pesadas.

O objetivo será calibrar energia por tarefa útil, transições de repouso, latência de despertar e execução, relógios e ACK dos trabalhadores. Os perfis hipotéticos só serão substituídos por medições quando houver domínio energético conhecido, condições registradas e serviço comparável. Medição ausente, inclusive RAPL indisponível, continuará ausente.

A aprendizagem corporal exigirá configuração do membro, sensores e limites conhecidos. A primeira avaliação deverá separar erro de modelo, atraso de comunicação e alteração física. Exploração só poderá ocorrer dentro do envelope autorizado e com reserva suficiente para serviço essencial, retorno e contenção. Recuperar energia ou temperatura não reabre automaticamente a autoridade.

**Saídas esperadas:** conjunto de dados com amostras completas e faltantes; comparação dos perfis com incertezas; avaliação causal de comandos; latência de quiescência por trabalhador; e decisão fundamentada sobre quais hipóteses podem ser calibradas. O encerramento deverá distinguir o que foi medido, inferido, simulado e permanece pendente. Cada rodada poderá ser retomada pelo seu estado salvo, sem pressupor trabalho contínuo entre mensagens.
