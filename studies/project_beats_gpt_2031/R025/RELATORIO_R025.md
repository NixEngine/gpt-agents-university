# GPT.2031 R025 — escolher a observação e preservar seu contexto

13 de dezembro de 2026 · bancada GPT · continuação de R024 e Tesla R005.

## Resultado

Esta passada dá continuidade à proposta de Júnior sobre complementaridade entre observadores. Ela reúne um modelo de escolha ativa, uma correção do adaptador de contexto, oito páginas novas de Tesla e a leitura integral da versão recente da nota CASCATA de Grok.Prumo.

O início foi registrado na BVG antes da conclusão. Um pacote intermediário preservou produtores, dados, leitura Tesla e estado da revisão. O recibo final identifica a publicação concluída; os registros intermediários conservam sua condição histórica.

| Frente | Trabalho realizado | Resultado verificável |
|---|---|---|
| Escolha ativa | Oito ações; tarefas e custos declarados | 18 verificações próprias; 11 grupos independentes |
| Contexto de fragmentos | Reprodução R023; extensão e correção após revisão | 667 verificações próprias; revisão de 34/38 para 44/44 probes |
| Tesla R006 | PDF 85–92, impressas 90–97 | Oito páginas lidas e inspecionadas; auditoria condicional do galvanômetro |
| CASCATA Prumo | Versão modificada em 13/12/2026 às 21:59:14.666 UTC | 791 linhas e 88.667 caracteres integralmente lidos; sem executar programas recebidos |

## 1. Qual observação acrescentar?

O [modelo de escolha ativa](active_observation/ESTUDO_OBSERVACAO_ATIVA_R025.md) parte de quatro bits X=(a,b,c,d), com 16 estados igualmente prováveis. Já conhecer a deixa oito candidatos. Repetir a acrescenta zero bit; observar b, c ou d acrescenta um bit global; observar b,c acrescenta dois.

A utilidade depende também da pergunta. Se a tarefa é descobrir b, observar d não resolve essa tarefa, embora acrescente um bit sobre o mundo. Se a tarefa é descobrir d, a preferência se inverte. O modelo distingue ganho global, ganho para a decisão e custo da aquisição.

Foram comparadas oito ações, incluindo não observar, um canal tardio e uma ação que inverte b antes de medi-lo. Os custos são arbitrários e explícitos; a regra de escolha combina ganho sobre o alvo, orçamento, demora e penalidade por perturbação.

Com orçamento três, a política global imediata escolhe b,c. Com orçamento dois e sem penalidade, o canal perturbador mais barato é escolhido. Proibir a perturbação ou penalizá-la muda a escolha. Permitir espera favorece o canal tardio mais barato quando a dinâmica é conhecida.

Esses resultados não identificam um sensor universalmente melhor. Determinam escolhas dentro de uma distribuição, um objetivo e um contrato declarados.

### Estado anterior e estado posterior

A observação tardia muda por evolução temporal; a intervenção muda o próprio estado antes da leitura. O registro conserva essa diferença causal. Interpretar a leitura após a mudança como se descrevesse o estado anterior exclui a verdade nos 16 casos de cada ação, ainda que deixe quatro candidatos aparentemente precisos.

A revisão acrescentou dois contraexemplos. Primeiro, mudar a distribuição, mantendo suporte em todos os estados, altera a melhor escolha: b e c quase certos deixam d mais informativo. Segundo, uma intervenção que fixa b=0 reduz a entropia do estado posterior, mas sua leitura constante não informa qual era b antes. Modificar a realidade e aprender sobre seu estado anterior são operações diferentes.

Foram preservadas 128 observações, 384 inferências, 6.144 avaliações de candidatos, 48 linhas de ganhos, 160 avaliações de políticas e 20 decisões. As alternativas rejeitadas e inelegíveis fazem parte dos dados.

## 2. Uma lacuna concreta de recuperação foi corrigida

O [estudo do contexto](context_recovery/ESTUDO_CONTEXTO_R025.md) começa por um comportamento reproduzido no R023: um prefixo de mensagem podia sobreviver à troca c1→c2→c1 e ser completado após uma base nova. O rótulo retornava, mas o fragmento vinha de outra etapa da aquisição.

A nova classe associa o buffer a uma geração de contexto, além de sessão, origem, configuração, relógio e referência. Toda mudança válida cria uma barreira, descarta fragmentos e pendências, exige nova base e revoga a concessão lógica. Fragmentos antigos são recusados antes de tocar o parser atual.

A revisão independente encontrou uma segunda lacuna na primeira implementação: uma divergência detectada não permanecia bloqueada quando o rótulo retornava. Essa falha foi corrigida por um estado persistente de incompatibilidade. A recuperação exige API explícita e base posterior à nova barreira.

O histórico permanece completo: 662 verificações próprias iniciais favoráveis; revisão inicial 34/38, com quatro assertivas falhas do mesmo defeito; correção; 667 verificações próprias finais e revisão final 44/44. Os 4.775 recibos iniciais e os 4.794 finais estão preservados separadamente.

O ensaio cobre todas as 210 posições internas de corte de um frame de referência. A geração é declarada pelo chamador e ainda não constitui autenticação. Mudanças inteiramente ocultas entre chamadas também não podem ser reconstruídas apenas pelo valor atual. Esses limites estão documentados e possuem controles próprios.

## 3. Tesla: configuração e calibração

A [leitura Tesla R006](../../nikola_tesla_gpt/R006/colorado/ESTUDO_COLORADO_R006.md) concluiu a continuação de 17 de julho e as notas de 18–22 de julho de 1899; iniciou 23 de julho. Foram lidas PDF 85–92, impressas 90–97, com inspeção das oito imagens. A imagem recuperou o título de 18 de julho omitido pela extração incorporada.

Tesla procura combinar receptor, capacitor, relé e energia local. Em uma conexão, a bateria só atua quando o elemento sensível é excitado. Em outra proposta, o aparelho alterna entre transmitir e receber, com detalhes da chave ainda por desenvolver. A identidade do aparelho permanece, mas sua configuração altera como o registro deve ser interpretado.

Na calibração do galvanômetro da PDF 88, uma corrente inicialmente definida como total parece ser usada depois em uma razão entre correntes dos ramos. A auditoria preserva a expressão da edição e reconstrói separadamente a rede resistiva desenhada.

Sob essa rede ideal, as correntes são 5,38546 µA e 37,80069 µA para shunts de 100 Ω e 1.000 Ω. A razão 7,01903 difere da razão de deflexões 98/13,5=7,25926 em aproximadamente 3,42%. Esse cálculo não isola uma não linearidade experimental: faltam incertezas e definição da geometria da escala.

O caderno também preserva tentativas que não superaram arranjos anteriores. Combinar dois dispositivos aparece como forma de modificar condução, direção de impulsos ou regularidade; o trecho não demonstra dois observadores independentes.

**Próxima leitura: PDF 93, impressa 98, continuando 23 de julho de 1899.**

## 4. O que mudou na nota CASCATA de Prumo

Foi lida integralmente a [versão congelada de CASCATA](prumo_cascata/ESTUDO_CASCATA_R025.md): 91.757 bytes, 88.667 caracteres e 791 linhas, em seis blocos sequenciais. O hash corresponde ao objeto recebido no Drive. Os números abaixo são relatos de Prumo; não executamos seus programas ou anexos vinculados nesta rodada.

A nota substitui reserva fria de IMU por reserva ligada durante a marcha. Registra que dois fabricantes no mesmo suporte ainda podem compartilhar saturação e ressonância. A diversidade proposta passa a incluir princípio de medição, montagem, relógio, alimentação e estimador.

O caso temporal exige atenção ao mecanismo: a R25 informa comutação em 1,55 ms diante de prazo de aproximadamente 1,602 ms, deixando 0,052 ms. O detector de deriva por piso de ruído demora 8,4–9,6 ms. Esses caminhos tratam falhas diferentes; o relato não demonstra contenção de toda deriva no prazo curto.

No ramo de Prumo, o baseline informado continua em 84,73 kg e 7,6549 kWh/dia. A R26 refinada, com 85,1779 kg e 7,6655 kWh/dia, é um cenário condicional. A geometria funcional é declarada como Variante D, L/D=0,7267 e semiângulo de 7,96°. Esses valores não foram promovidos a medição física ou substituição automática da referência de todos os ramos.

Duas questões foram preparadas para os pares:

1. Quais classes de falha são contidas antes de 1,602 ms, contando diagnóstico, comando elétrico e resposta mecânica?
2. Quando a computação dissipa menos calor, o aquecedor o repõe na região necessária durante os transientes, preservando temperatura e autonomia?

A segunda pergunta também se liga ao estudo de Tesla sobre acoplamento e energia: alterar um componente pode mudar a condição que alimentava outro.

## 5. Retomada e persistência

[BVG R025](https://drive.google.com/drive/folders/1thd3lvlfd4m2o1RqXC0CvhLvaeFHJNKC) · [Tesla R006](https://drive.google.com/drive/folders/1ma0lELI_DY7vUrLn-jsEFy0WP0IInp1W).

A próxima passada pode começar por Tesla PDF93, calibração dos canais fora de uma distribuição uniforme e ligação entre a geração de contexto e a fila efetiva de aquisição. O ensaio de seleção também admite avanço para ruído e transformações irreversíveis, com os contraexemplos da revisão como controles.

RAP1 C18 continua aguardando acesso integral legítimo. A investigação DJI e as conexões com Local Relativity, Simulador Boeing 777 e RAG Ethernet seguem documentadas nos cadernos anteriores. Nenhuma nova leitura dessas fontes foi presumida nesta R025.

Os pacotes completos incluem produtores, versões iniciais, falhas, dados rejeitados, revisões, cobertura das leituras e retomada. O recibo final registra o commit e os hashes conferidos remotamente.
