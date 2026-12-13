# R025 — requisitos anteriores à implementação

Modelo próprio de escolha ativa da próxima observação, motivado pela proposta de Júnior. Nenhum custo ou canal representa espécie, drone ou instrumento real.

1. Mundo inicial uniforme X=(a,b,c,d), 16 estados. A observação anterior de a deixa oito candidatos. O alvo global é o estado anterior à próxima ação, em t=0.
2. Canais: repetir a; observar b, c ou d; observar conjuntamente b,c; observar b após uma época sob dinâmica declarada que inverte b; e inverter b por intervenção antes de observá-lo. Conservar separadamente evolução temporal e intervenção.
3. Custos declarados em unidades arbitrárias: repetir a custa 1; b,c,d custam 2; b,c juntos custam 3; b tardio custa 1 e demora uma época; b perturbador custa 1 e altera um bit. Os demais canais são imediatos e não alteram o estado.
4. Enumerar todas as observações e todos os candidatos, compatíveis e rejeitados. Para as ações tardia e perturbadora, comparar inferência correta sobre o estado inicial, inferência incorreta que ignora a alteração e projeção para o estado após a observação.
5. Calcular ganho esperado de entropia condicional ao a já conhecido, usando a distribuição uniforme declarada. Distinguir ganho sobre X do ganho sobre tarefas b e d. Não usar redução de candidatos como utilidade universal.
6. Selecionar por ganho menos penalidade explícita de perturbação, respeitando orçamento, demora máxima e número máximo de bits alterados. Desempate explícito: menor custo, menor demora e identificador lexicográfico. Manter todos os canais avaliados, inclusive os inelegíveis.
7. Incluir políticas que revelem escolha de b versus d, ganho do canal conjunto sob orçamento suficiente, inutilidade de a redundante, escolha de observação tardia quando admitida e alteração da escolha quando a perturbação é penalizada ou proibida.
8. Escrever resultados, dados completos CSV/JSONL, estudo e manifesto. Não modificar R024 nem publicar remotamente. Verificações próprias permanecem separadas da revisão independente posterior.
