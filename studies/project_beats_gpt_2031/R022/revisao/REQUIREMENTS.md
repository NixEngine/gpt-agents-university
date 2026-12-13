# R022 — requisitos e oráculos independentes de comando e recuperação

Estado: requisitos fechados antes de abrir a implementação R022. Data: 13 de dezembro de 2026. Revisor: agente `rap1_registries_r020`. Nenhum código de `event_control` foi inspecionado ou executado para elaborar este documento. Os resultados abaixo são expectativas analíticas para um modelo sintético, não resultados já obtidos.

## 1. Escopo e premissas

O objeto é um modelo finito de admissão de comandos, seletor e recuperação local. A máquina N0 → P → N1 → S → N0 é motivada pela reconstrução documental da US613809A. Identificadores digitais, enquadramento de bytes, relógios, épocas, deduplicação e autorização são adições contemporâneas explícitas. O modelo não reproduz os relés, a dinâmica do barco, Ethernet ou um sistema de controle físico. Os rótulos históricos K′/K″ continuam discrepantes; usar as funções P/S sem escolher silenciosamente um rótulo.

As entradas são confiáveis somente no escopo assumido pelo ensaio. Um campo de identidade não autentica seu emissor. Um intervalo de aquisição fornecido não demonstra calibração do relógio. Flags de disponibilidade, referência e autoridade representam condições do cenário; o ensaio não descobre sozinho sua verdade física.

O estado precisa distinguir pelo menos:

| Elemento | Contrato mínimo |
|---|---|
| Fase lógica q | N0, P, N1 ou S; contador do operador separado do receptor |
| Estado sintético r | Posição de leme ou acumulador explicitamente abstrato; não deduzido somente de q |
| Referência desejada | Valor, identidade/época e validade corrente; não confundir com referencial de coordenadas |
| Prontidão e recursos | Detector, atuador/energia e dependências compartilhadas, se representados |
| Transporte | Enlace, buffer incompleto, quadros completos e mensagens recebidas |
| Registro de comandos | Identidade estável, conteúdo, épocas, aquisição e primeiro recebimento |
| Autoridade | Escopo e validade separados de conectividade e frescor |
| Evidência do efeito | Aplicação local e observação do resultado diferenciadas |

Para um comando, `source_epoch` identifica a geração do produtor; `config_epoch` identifica configuração; `clock_epoch` identifica o domínio/mapeamento temporal; `reference_epoch` identifica a referência desejada vigente. A época de conexão pode ser outra variável. Igualar esses campos exige uma regra expressa, não uma coincidência de nomes.

Tempos dos casos temporais são inteiros em ns. Booleanos não são timestamps ou sequências. A execução é sequencial; a revisão não alegará atomicidade distribuída ou com hardware.

## 2. Invariantes transversais

1. **Transição por evento admitido.** Em modo protegido, somente um comando completo, válido, não aplicado antes e autorizado no uso pode avançar q. Intenção de envio, fragmento, heartbeat, ACK de transporte e reconexão não avançam o seletor.
2. **Recibo com estágio.** Registrar recebimento, admissão, aplicação e efeito observado separadamente. Uma confirmação de um estágio não certifica os seguintes. Um retorno de função que atualizou q é aplicação no modelo; não é observação física de um leme.
3. **Idempotência definida.** Uma mesma identidade com mesmo conteúdo conserva aquisição e aplica no máximo uma vez. Identidade igual com conteúdo/época de referência conflitante não é duplicata inofensiva: exige conflito explícito, sem substituir a evidência silenciosamente.
4. **Revalidação no uso.** Seleção anterior não congela prazo, referência, quarentena ou autoridade. A função que aplica precisa consultar seus estados atuais. Uma alteração de referência entre seleção e uso invalida o comando dependente da referência antiga, ainda que seu número de sequência aumente.
5. **Recuperação delimitada.** Restaurar detector, enlace, parser ou fase só restaura a condição nomeada. Não implica restaurar r, trajetória, referência ou autoridade. A prontidão para receber não comprova o êxito anterior.
6. **Não renovação artificial.** Recepção tardia, duplicata, heartbeat, novo handshake e troca de rótulo de sessão não reescrevem a aquisição original. Nova autoridade não transforma informação vencida em fresca.
7. **Ausência explícita.** Estado, relógio, referência ou confirmação indisponível permanece desconhecido. Não converter em zero, estado nominal ou autorização por padrão.

O R021 fornece qualificação temporal e revalidação de seu armazenamento. Sua função temporal isolada não verifica quarentena posterior; seu `actuator_authority` continua falso. A R022 terá de compor uma regra adicional, sem reinterpretar aquele falso como uma autorização implícita.

## 3. Sete casos discriminantes

Os identificadores A01–A07 conservam o plano da R002A. Os pequenos subcasos abaixo discriminam hipóteses dentro desses sete casos, sem formar uma contagem artificial de experimentos independentes.

### A01 — um evento perdido muda a fase

Premissa: fase inicial N0, evento aceito avança exatamente um quarto de ciclo, sem deslocamento contínuo entre eventos neste primeiro oráculo. O operador emite E1, E2 e E3; o receptor converte somente E1 e E3.

| Após | Contagem do operador | Fase esperada pelo operador | Fase do receptor |
|---|---:|---|---|
| E1 | 1 | P | P |
| E2 perdido | 2 | N1 | P |
| E3 | 3 | S | N1 |
| E4 recebido | 4 | N0 | S |

A diferença de fase permanece −1 módulo quatro. Um novo evento comum não ressincroniza as contagens. A conclusão depende do mecanismo de avanço relativo; não se aplica automaticamente a um protocolo moderno de comando absoluto.

### A02 — duplicata, enquadramento e aplicação são coisas distintas

Oráculo do seletor sem proteção: partindo de N0, duas conversões efetivas do mesmo comando produzem P e depois N1. Oráculo protegido: duas mensagens idênticas com a mesma identidade produzem uma aplicação, permanecendo em P após a segunda entrega. Dois comandos distintos podem produzir duas aplicações, se todas as outras condições forem satisfeitas.

Para enquadramento, pode-se usar uma gramática sintética delimitada por `\n`. O fluxo `ADV:1\nADV:2\n` deve produzir dois quadros completos tanto em um bloco quanto em `[ADV:, 1\nADV, :2\n]`. `ADV:1` sem delimitador produz zero quadro completo. O número de chamadas de leitura/escrita não é o número de eventos. O fluxo `ADV:1\nADV:1\n` contém dois quadros, porém uma única aplicação no modo protegido.

Isso não testa TCP. Testa a independência entre fronteiras dos blocos e do protocolo escolhido. A política para resto incompleto na desconexão precisa ser expressa; recomenda-se descartá-lo quando a sessão é invalidada, impedindo compor inadvertidamente um comando de duas sessões. Confirmação de bytes ou de quadro não é confirmação do efeito.

### A03 — sequência não prova idade ou validade da referência

Prazo D = 1 602 000 ns, com limite inclusivo, conforme R021. Para aquisição pontual g = 0, chegada r = 1 000 000 e uso u = 1 700 000, a idade é 1 700 000 ns: vencida, mesmo com sequência 100 maior que todas as anteriores.

Para aquisição g = 1 000 000, chegada 1 100 000 e uso 1 200 000, a idade é 200 000 ns: fresca. Se o comando foi calculado sob R1 e a referência corrente é R2, não se aplica. A rejeição deve conservar a diferença entre frescor temporal e referência incompatível.

Na fronteira, g = 0 é temporalmente elegível em u = 1 602 000 e vence em u = 1 602 001. Seleção anterior à fronteira não concede uma aplicação posterior. Os mesmos cuidados do R021 valem para relógio desconhecido, intervalo ambíguo e conflito posterior à seleção.

Para aquisição em [g_lo,g_hi], sob premissa causal válida, a idade superior é u−g_lo; usar o limite conservador. Sem a premissa ou mapeamento válidos, não fabricar idade pontual. Época correta também não autentica a fonte.

### A04 — dois neutros observáveis agora, próximos estados diferentes

Defina saída de direção d(N0)=d(N1)=0, d(P)=+1 e d(S)=−1. O sinal positivo é convenção sintética para P. Dois estados (N0,r=0) e (N1,r=0) têm a mesma saída de direção e a mesma indicação que dependa apenas de r. Um único evento recebido leva respectivamente a P e S. Com um tick de evolução `r ← r+d(q)`, produzem +1 e −1. Portanto, igualdade da indicação instantânea não determina a próxima resposta.

Isso não prova que os estados sejam indistinguíveis sob toda história ou intervenção; a própria intervenção acima os distingue. Registrar qual observação foi comparada e qual informação histórica estava disponível.

Oráculo da fase recuperada: iniciar em (N0,0), avançar a P e manter dois ticks; avançar a N1 e manter um; avançar a S e manter um; avançar a N0 e manter um. Com saturação em [−8,+8], nunca atingida, os valores de r após os cinco ticks são [1,2,2,1,1]. Ao final q=N0, mas r=1, diferente do início. Uma linha de base que permanece em N0 conserva r=0. O retorno módulo quatro não restaura o estado nem sua história. Essa sequência é um acumulador de posição abstrato; não calcular ou alegar trajetória hidrodinâmica a partir dela.

### A05 — reconexão não restaura autorização nem rejuvenesce a fila

Fixar no cenário que a autoridade está ausente ou foi revogada antes da desconexão. Reconectar em 3 000 000 ns altera apenas a condição de transporte. Um comando adquirido em 0 e ainda na fila excede D quando chega/é usado após esse instante. Reconexão e heartbeat não mudam esse resultado.

Um comando novo, adquirido em 3 000 000, recebido em 3 100 000 e usado em 3 200 000, pode ser fresco e compatível com a referência, mas continua sem aplicação enquanto faltar autoridade. Um ato separado de concessão, com escopo explícito, pode habilitar a regra sintética somente após nova verificação dos demais requisitos.

Este cenário não pressupõe que toda autorização de qualquer sistema expire ao perder enlace. Exige que reconectar, sozinho, não crie uma autorização ausente. A política escolhida de revogação e persistência de deduplicação deve estar declarada. Restaurar o detector ou esvaziar o buffer também não certifica a trajetória anterior.

### A06 — dois caminhos podem ter uma dependência comum

Oráculo booleano mínimo: disponibilidade de evidência em A = A_up ∧ C_up; em B = B_up ∧ C_up, onde C é uma dependência compartilhada declarada.

| A_up | B_up | C_up | Evidência disponível em A/B |
|---|---|---|---|
| verdadeiro | verdadeiro | verdadeiro | verdadeiro / verdadeiro |
| falso | verdadeiro | verdadeiro | falso / verdadeiro |
| verdadeiro | verdadeiro | falso | falso / falso |

Se C representa um relógio/mapeamento válido, ambos os enlaces podem continuar conectados e confirmar recepção enquanto nenhuma mensagem recebe frescor demonstrado. Se representa energia ou atuador, o alcance é outro e precisa ser identificado. Não misturar os significados de conexão, evidência e atuação.

Duas rotas entregando a mesma identidade não produzem duas aplicações. Duas confirmações derivadas da mesma aquisição/recurso não se tornam evidências independentes por terem nomes diferentes. Esse oráculo é lógico, não uma estimativa de taxa de falha ou probabilidade medida.

### A07 — fallback requer estado, referência e recursos próprios

Uma regra local ilustrativa `u = sign(referência − r)` exige r e referência atuais, na mesma convenção, além de recursos e autoridade locais. Com r=−1 e referência=+1, válidos e disponíveis, seu comando lógico é +1. O mesmo cálculo não é autorizado quando r é desconhecido, quando a referência atual falta, ou quando a autorização local está ausente.

Essas indisponibilidades devem produzir motivo explícito e a política degradada declarada. Recusar o comando remoto vencido não constitui, por si, um controlador local. Manter o último ângulo, desenergizar direção e desenergizar propulsão são ações diferentes; nenhum desses nomes deve aparecer como “parada garantida” sem o contrato correspondente.

O fallback deve declarar suas dependências. Se utiliza o mesmo estado ou referência afetados pela causa comum de A06, não pode ignorar essa indisponibilidade. Um caminho local com informações realmente independentes pode permanecer elegível, mas isso é uma premissa adicional verificável no cenário.

## 4. Critério da revisão posterior

A revisão dirigida verificará os sete resultados lógicos, os pontos de alteração de estado e a correspondência entre código, recibos e conclusões. Probes pequenos buscarão apenas contradições concretas: avançar em fragmento/duplicata; aplicar seleção expirada ou de referência antiga; autorizar por reconexão; declarar recuperação global por fase; ou executar fallback sem suas condições.

Não será necessário regenerar campanhas anteriores nem ampliar para fuzzing genérico. Um defeito encontrado terá entrada mínima, esperado, observado e hash da implementação preservados. Uma alteração posterior será rechecagem focada. Contagem de assertions não será apresentada como número de cenários físicos ou validações históricas.

## 5. Fontes lidas antes da implementação

Os caminhos seguintes são relativos a `/workspace/scratch/6cf1ec619e6f/work/`. A leitura é dos documentos locais; não é nova leitura das fontes históricas citadas dentro deles.

| Arquivo | Cobertura direta para estes requisitos | SHA-256 |
|---|---|---|
| Tesla_R002A/README.md | 1–48; plano A01–A07 e distinções de épocas | `e1f892690e9c31bc8cad43e75bee05087114724f98cf14f24016705b053dbb0d` |
| Tesla_R002/patente/state_model.json | 1–72; máquina conceitual e limites | `5521b83fae6e5bbc0019cbe467998ae3f696a1c90fc39149281785b8694c1fca` |
| Tesla_R002/patente/CADERNO_US613809A.md | 1–75, 76–150, 151–216; blocos completos | `0784a7da82aebf1ace46dbef066d6a2c18a20783c632f5d465bb55c462b153b0` |
| R021/message_age/message_age.py | 1–135 e 136–277; inspeção estática integral | `fcc2813bcd4dbfba250ba390caca2a82aa3ede2906112debd03b254a453dbd93` |
| R021/revisao_idade/REQUISITOS_E_ORACULO.md | 1–92 | `237679a6e76fb197dc5f341f0af6c95291ad57bda4309b0d3534adad40ab4cd7` |
| R021/revisao_idade/REVISAO_FINAL.md | 1–74 | `43a76d7b58f70f182d09e6c181bf447951e84241e17c9b35110fd37f2b586afd` |

Uma tentativa anterior de mostrar o caderno inteiro foi truncada pelo contexto; não foi contada como leitura. Os três blocos acima repararam integralmente essa tentativa. A releitura do R021 não executou o programa nem foi contada como uma nova campanha de testes. Nenhum arquivo de implementação ou artefato já fechado foi alterado; nenhuma publicação remota foi realizada.
