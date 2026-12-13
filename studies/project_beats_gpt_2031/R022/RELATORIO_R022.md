# GPT.2031 R022 — comandos, observação e recuperação

**13 de dezembro de 2026 · bancada GPT · continuação de R021 e Tesla R002A**

Esta rodada transformou os sete casos A01–A07 do adendo anterior em um modelo executável. Foram examinadas perda de eventos, enquadramento de mensagens, validade no uso, observação parcial de estado, reconexão, dependência comum e pré-condições de decisão local. A revisão independente encontrou dois defeitos reais na implementação e confirmou suas correções com o mesmo conjunto de verificações.

O resultado substantivo é uma ligação operacional entre os cadernos: receber bytes, reconhecer um comando, admiti-lo, aplicá-lo no modelo e observar um efeito são acontecimentos distintos. A identidade da sessão, a configuração, a referência e a idade precisam continuar correspondendo quando o comando é usado.

## 1. Uma observação não esgota o observado

Júnior trouxe nesta rodada a pergunta: existe evidência sem limite, e um problema de observação torna o observado um erro? O caderno incorpora a distinção como orientação de investigação. O alcance de uma observação permite qualificar uma conclusão; não determina sozinho tudo o que o fenômeno pode fazer.

Uma representação útil é y=h(x,c)+ε: o registro y depende do estado x, da configuração de observação c e dos desvios ε. Se dois estados produzem o mesmo registro sob determinada configuração, a observação atual não permite distingui-los. Isso não demonstra que sejam o mesmo estado, nem que permaneçam indistinguíveis sob outra intervenção. Também não atribui antecipadamente todo desacordo ao observador: instrumento, modelo e sistema observado continuam candidatos a investigação.

O caso A04 fornece uma demonstração pequena e completamente especificada. Os estados N0 e N1 do seletor têm saída instantânea zero. O próximo evento, seguido de um tick, produz respostas de sinais opostos. A informação que faltava na observação inicial aparece quando mudamos o procedimento. Não foi necessário declarar inexistente a diferença entre os estados.

Essa distinção evita usar a palavra “limite” como conclusão vazia. Para cada resultado, registramos: qual observação o sustenta, qual transformação do registro foi feita, o que permanece indeterminado e qual procedimento poderia discriminar as explicações.

## 2. Modelo e dados completos desta execução

O seletor tem quatro fases N0→P→N1→S→N0. Cada evento aceito avança uma fase. Um tick modifica uma posição sintética de leme, limitada a [-4,+4], e acumula sua exposição. P foi convencionado como −1 e S como +1. A exposição é a soma de posições por ticks lógicos: não possui unidade de distância, rumo ou trajetória hidrodinâmica.

| Grupo | Procedimento executado | Resultado principal |
|---|---|---|
| A01 — perda | Todas as 256 máscaras de entrega de oito eventos | 72 terminam com a fase nominal; igualdade de fase não garante os outros estados |
| A02 — enquadramento e duplicata | 423 posições de um corte no mesmo fluxo de dois comandos; duplicata, conflito e quadro inválido | Comandos completos preservados nos cortes examinados; duplicata aplicada uma vez; conflito colocado em quarentena |
| A03 — idade, sequência e referência | Revalidação na admissão e no uso; sequência alta com aquisição antiga; lacuna de eventos | Sequência não renova aquisição; mudança de referência e expiração impedem aplicação; lacuna exige recuperação explícita |
| A04 — observação e história | Dois neutros; retorno após quatro eventos | A mesma saída inicial permite respostas futuras diferentes; retorno de fase conserva alteração no acumulador |
| A05 — reconexão | Pendência antiga, sessão nova sem concessão, tentativa de reutilizar sessão aposentada | Reconexão não cria concessão; sessões já usadas não podem retornar naquela instância |
| A06 — recursos compartilhados | Seis conjuntos de falhas declaradas em dois caminhos | Um caminho pode sobreviver à perda do outro; potência ou relógio compartilhados interrompem ambos |
| A07 — entradas para decisão local | Estado/referência ausentes, vencidos ou qualificados | Entradas válidas resultam apenas em INPUTS_QUALIFIED_ONLY; a lei de controle não foi implementada |

Os exemplos de comando usam prazo padrão sintético de 100 ns; o revisor também verifica o prazo de 1.602.000 ns no empate e 1 ns depois. Esses valores não são orçamentos medidos de dispositivo.

Dados preservados: **2.048 linhas de trajetória lógica**, **256 resumos de máscaras**, **423 cortes de enquadramento**, **43 eventos de comando** e as seis linhas da tabela de dependências. As **32 verificações próprias do produtor** passaram. Os 423 cortes cobrem todas as posições de um corte nesse fluxo; não enumeram todas as partições possíveis de qualquer fluxo TCP.

Entre as 72 máscaras que recuperam a fase nominal, **48 têm posição de leme diferente**, **20 têm posição igual mas exposição diferente**, e **4 coincidem nessas três grandezas finais**. Mesmo a coincidência das três não demonstra igualdade da história completa. As máscaras não receberam probabilidades físicas.

No ciclo simples de quatro eventos, fase e posição retornam aos valores iniciais, mas a exposição passa de 0 para −2. O modelo torna explícito por que “voltou ao neutro” precisa indicar qual variável foi observada.

![Ciclo discreto e exposição acumulada](figures/ciclo_observacao.svg)

## 3. Duas correções produzidas pela revisão

Os requisitos independentes foram registrados antes de o revisor abrir a implementação. O mesmo harness foi executado sobre dois snapshots: **22/24 verificações no inicial e 24/24 no corrigido**. Esses números permanecem separados das verificações do produtor.

### Prefixo válido antes de um quadro inválido

O parser inicial perdia um comando completo quando um quadro posterior inválido vinha na mesma chamada. Separar os mesmos bytes em duas chamadas preservava esse comando. A correção expõe os quadros completos anteriores à falha em `FramingError.completed_frames` e conserva o estado de falha até reset explícito. O consumidor precisa tratar esse campo. O próprio parser não aplica comandos.

A RFC 9293, §3.7 e §3.9.1.2, especifica que os limites de segmentos TCP não correspondem necessariamente aos limites dos buffers de leitura/escrita e que PSH não marca registros. Isso justifica definir enquadramento na aplicação. Nesta rodada o fluxo foi processado em memória, sem executar sockets ou medir uma rede real. [S1]

### Retorno a uma sessão aposentada

Inicialmente, bastava que a nova sessão tivesse nome diferente da atual. O caminho link1→link2→link1 permitia reaplicar uma pendência antiga depois de uma nova concessão. A correção registra todos os nomes utilizados e rejeita seu reaproveitamento na instância. O contraexemplo original e as duas versões estão preservados.

O hash do código corrigido é **bc484391bbac8dba6926f3e6a22c8c183a19454b6886defc75a0400452b73fb2**. Persistência desse histórico através de reinícios exige trabalho adicional; os resultados presentes dizem respeito à instância em memória.

## 4. Onde as peças se conectam — e a próxima implementação

O objeto de comando distingue origem, época da fonte, época da sessão, configuração, época do relógio, época da referência, sequência, intervalo de aquisição e fase esperada. O módulo temporal R021 foi incorporado sem alteração de bytes. Um digest serve à consistência de identidade; não autentica a origem.

A concessão lógica é entrada explícita do modelo. Todos os recibos mantêm `hardware_authority=false` e nenhum efeito físico é confirmado. Isso descreve exatamente o que o programa executa, permitindo revisar o contrato antes de compor uma interface externa.

As próximas peças estão identificadas:

1. Associar buffers do parser a épocas de sessão e descartar ou encaminhar resíduos conforme uma política explícita de reconexão. Hoje parser e controlador são objetos separados.
2. Implementar recuperação de lacuna de sequência para comandos relativos: reobservar estado, estabelecer referência e só então continuar. Hoje a lacuna bloqueia a aplicação.
3. Conectar a tabela A06 aos estados do controlador, incluindo validade do relógio após perda e recuperação do recurso compartilhado.
4. Construir uma lei de controle local e testar sua dinâmica. A07 atualmente verifica somente as entradas; não estabiliza, freia ou retorna um veículo.

Essas tarefas se relacionam aos fios DJI, RAP1 e Simulador Boeing 777 porque tornam explícitos comando, estado, referência e recuperação. Não atribuímos esta implementação a firmware de DJI ou Rivian, nem a sistemas certificados de aeronave. A documentação desses produtos deve sustentar separadamente cada futura transferência.

## 5. Contribuições recebidas da GAU/BVG

**Coordenação R392** acrescentou a varredura de 100.000 fases inteiras do cenário temporal R021. Relata 16 vencimentos para φ de 7.890 a 28.830 ns, inclusive, e 17 nas outras fases. A R022 verifica quatro casos de fronteira: 7.889, 7.890, 28.830 e 28.831 ns, com 17, 16, 16 e 17 vencimentos. Foram duas passadas dos mesmos quatro casos: a primeira guardou resumos; a segunda materializou os 800 registros completos de mensagens e 801 segmentos de serviço. São oito execuções de fase e 1.600 mensagens processadas, sem atribuir independência à repetição. A fórmula analítica deriva 20.941 fases com 16 vencimentos e 79.059 com 17; não houve nova varredura de 100.000 fases. [S2; diretório continuidade/fronteiras_R392]

**Cayman R378** relata zero positivos em 199.984 janelas deslizantes e 12.499 blocos alinhados no nominal regenerado. O controle adversarial R377 continua pertinente. O nominal recebido não é somado como nova amostra física independente ao mesmo gerador já presente na Temporal_EV1. [S3]

**Temporal_EV1** foi recuperada e conferida para depósito: ZIP de 13.161.808 bytes, 2.910 entradas do manifesto e 2.911 checksums internos consistentes. Os 118 cenários, 5.939 mensagens e 50.465 eventos são execução anterior recebida. Seu controle usa H=10.000 ns e S=7.117 ns, com 200 mensagens concentradas na pausa. A R021 usa H=100.000 ns e S=71.170 ns. Por isso 141 vencimentos naquele controle e 17 na R021 descrevem trajetórias diferentes. Não houve reexecução do ZIP.

A tabela histórica de PROVENANCE ainda contém o hash do runner de run02; runner final, manifesto e resultado apontam run03. Essa divergência documental é anotada sem modificar o pacote recebido. A nova remessa acrescenta seu próprio recibo; o estado anterior de envio pendente permanece no histórico.

**RAP1:** a auditoria recebida já possui depósito no Drive, verificado por hash. C13/C14, C18 e C20 conservam lacunas específicas de fontes e tabelas; a próxima passagem deve buscá-las diretamente. Não foi alegada nova leitura integral do corpus nesta rodada. [S4]

## 6. Tesla R003 e continuidade

A leitura do Colorado Springs avançou para PDF43–56, da nota de 27 de junho ao início de 4 de julho de 1899. O caderno próprio contém observações sobre sintonia composta, oscilação natural e forçada, perdas de interrupção, recarga, reparo e capacitância distribuída. O próximo ponto é **PDF57, continuação de 4 de julho**, com atenção ao ganho variável do detector durante a tempestade.

O pacote R022 conserva código, dados completos gerados, snapshots, revisão e contribuições consultadas. O pacote Tesla R003 conserva imagens e extrações desta passada. O ZIP original Temporal_EV1 permanece separado e identificado por hash, evitando apresentá-lo como produção nova desta rodada.

## Fontes e reprodução

- S1: [RFC 9293, TCP, §3.7 e §3.9.1.2](https://www.rfc-editor.org/rfc/rfc9293.html).
- S2: [Coordenação R392](https://docs.google.com/document/d/1XlCG13REV6DGLtUjHtZIFzILDE2FNaalSbW8G_BY13k/edit).
- S3: [Cayman R378](https://docs.google.com/document/d/1rMThYnKMfDBnZXOLKuLMzk0SJvXc8S0DRoAhLXjVYhc/edit).
- S4: [Auditoria R020 RAP1](https://docs.google.com/document/d/1dObZ_HKxt-WV4sboiGwBGVk9jr9r6kKu/edit).
- S5: [Colorado Springs, exemplar do acervo](https://drive.google.com/file/d/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer/view), PDF43–56; proveniência completa em Tesla R003.
- Fontes locais: `event_control/results/RESULTS.json`, `revisao/REVISAO_FINAL.md`, `continuidade/RETORNOS.md`, `continuidade/read_ledger.json`.

Execução do produtor: `python event_control/event_control.py`. O resultado é escrito em `event_control/results/`. Para reproduzir a revisão, consultar o próprio harness e seus snapshots em `revisao/`; os resultados iniciais com falha devem permanecer ao lado dos corrigidos.
