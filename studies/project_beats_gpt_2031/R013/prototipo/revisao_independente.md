# R013 — Revisão independente do protótipo de observação e quiescência

## Parecer

**As alegações centrais estão de acordo com o código e com as 30 saídas preservadas.** A revisão foi estática: leitura integral de `observacao_quiescencia.cpp`, `README.md`, `resultados.jsonl` e `execucao.json`, seguida de conferência dos dados e hashes. O revisor não compilou ou executou o protótipo, não alterou esses quatro arquivos e não consultou hardware. Os códigos de retorno de compilação/execução são evidência registrada pelo produtor, não uma segunda execução independente.

Há 15 casos térmicos e 15 casos de ACK, mais uma linha de resumo. O resumo declara 30 verificações e zero falhas. Os 30 registros têm `pass: true`, e a lista de resultados de `execucao.json` coincide com o JSONL. O hash do fonte atual coincide com `source_sha256` registrado. Esta correspondência sustenta a integridade e a coerência do conjunto revisado; não é prova exaustiva de segurança ou de concorrência.

## Correspondência entre implementação e alegações

| Alegação | Evidência observada | Resultado |
|---|---|---|
| −40 °C é conservado com sinal | `Temperature.value` e `Reading.celsius` usam `double`; retorno conserva `t.value`; caso `minus_40_preserved` | Coerente |
| Zero presente difere de ausência | `present` é verificado antes da leitura; ausência retorna `nullopt`, zero retorna valor zero | Coerente |
| Unidade, finitude, faixa, idade e geração são exigidas | Ramos de `validate()` e 15 casos térmicos correspondentes; idade igual a 100 ns é válida, 101 ns não | Coerente |
| Medida válida não autoriza operação | Valor padrão do membro de autorização é `false`, não sobrescrito por `validate()`; os testes verificam esse campo | Coerente para o objeto retornado |
| ACK precisa chegar estritamente antes do prazo | `accept()` chama `poll(received_ns)` primeiro; `now-requested_ >= timeout_` trava | Coerente |
| Atraso é rejeitado mesmo sem polling na fronteira | Caso de chegada em 1101 para solicitação 1000/timeout 100; expiração vence antes de examinar o ACK | Coerente |
| Igualdade do prazo é timeout | Caso de chegada em 1100 rejeitado pela comparação `>=` | Coerente |
| Trabalhador, geração, transição, tempos e relato de quiescência são exigidos | Conferências em `accept()` e casos negativos preservados | Coerente |
| ACK tardio não limpa latch | `poll()` retorna em estado terminal; `accept()` rejeita se não está `awaiting`; caso após latch permanece travado | Coerente na mesma instância |
| Nenhuma autorização é reaberta | `PauseTracker::authorizes_operation()` sempre retorna `false` | Coerente; não existe atuação de autoridade neste protótipo |

A comparação temporal por subtração evita somar `requested_ + timeout_`. Enquanto o rastreador aguarda, a rejeição de regressão de relógio mantém `now >= last_now_ >= requested_` antes dessa subtração. Isso evita underflow nesse caminho sob o contrato de timestamps fornecido ao componente. Não demonstra sincronização entre relógios reais.

## Riscos e limites concretos

### R1 — O prazo não dispara sozinho

O estado só é atualizado por `poll()` ou `accept()`. Se o integrador apenas consultar `state()` depois do prazo sem chamar uma dessas operações, continuará recebendo `awaiting`. O protótipo satisfaz a alegação de rejeitar ACK atrasado na próxima chamada; ele não implementa interrupção temporal, escalonador ou watchdog independente. O README já menciona a cadência de polling como requisito de integração.

### R2 — `confirmed` registra confirmação passada

Após confirmação, `poll()` não reavalia relógio, prazo ou atividade do worker. `completed_confirmation_retained` testa deliberadamente esse comportamento. Portanto, `confirmed` significa que um relato consistente foi aceito naquele momento. Não significa que admissão continua fechada, que o worker nunca retomará trabalho, ou que uma saída física está isolada. O consumidor não deve convertê-lo em evidência de quiescência contínua sem um contrato adicional com o produtor e o atuador.

### R3 — O latch pertence a uma instância, não a uma autoridade externa

Não há método explícito de limpeza ou reinício. Entretanto, `PauseTracker` permite os construtores e operadores de cópia/movimentação gerados por C++, e o chamador pode substituir o objeto por uma nova instância. A redação “não há API que limpe o latch” deve ser entendida como ausência de método explícito no protocolo demonstrado. Não há garantia de persistência do latch após reconstrução, reinício ou reutilização de identidade. O README já exige identidade por vida do trabalhador; essa exigência é material para evitar reuso indevido de um ACK.

### R4 — Dados declarados não comprovam isolamento

`worker`, `generation`, `transition`, timestamps, `in_flight` e `admission_closed` vêm do chamador. O componente verifica consistência, não autenticidade ou observação física. Um emissor incorreto pode declarar zero operações e admissão fechada enquanto continua executando. Da mesma forma, `Reading.authorizes_operation` é um campo público do resultado e pode ser alterado pelo consumidor. Aqui a ausência de autorização é uma propriedade dos retornos produzidos, não uma barreira de segurança contra código externo. O README distingue corretamente confirmação lógica de isolamento físico.

### R5 — A cobertura é finita e não cobre todos os ramos

Os 30 casos não incluem os ramos `invalid_policy` de temperatura ou `invalid_request` do construtor, chegada exatamente um tick antes do prazo, valores próximos de `UINT64_MAX`, aceitação de um ACK correto após um ACK incorreto na mesma instância, nem chamadas concorrentes. Isso não contradiz a lista de testes do README, que descreve a cobertura finita e assume serialização. O teste `completed_confirmation_retained` passa o booleano `false` diretamente ao verificador; ele cobre retenção após `poll()`, não uma segunda tentativa real de `accept()` após confirmação. Não é necessário ampliar a bateria para sustentar as alegações limitadas desta rodada; esses casos passam a importar conforme o contrato de integração for definido.

## Conclusão de revisão

Não identifiquei contradição entre a lógica central, os 30 resultados e as alegações delimitadas no README. A frase sobre impossibilidade de limpar a trava merece qualificação à mesma instância e às operações explícitas. A contribuição demonstrada é um validador de registros e um rastreador serial de confirmação. Ela não demonstra controle de processos, corte elétrico, estado físico do atuador, potência, energia, aprendizagem, isolamento concorrente ou integração ao Px/Zero_Core.

Os hashes, a reconciliação de registros e os achados estão em `revisao_independente.json`. O fonte C++ não foi compilado ou executado pelo revisor; foi usado apenas um script próprio de leitura de JSON, contagem e hashing para reconciliar os registros.

## Revisão editorial posterior

Após o encerramento da leitura independente, foi autorizada e aplicada uma alteração exclusivamente editorial ao `README.md`: a garantia do latch passou a referir-se aos métodos explícitos na mesma instância, reconhecendo a possibilidade de substituição do objeto. Também foram explicitados o caráter histórico de `confirmed` e a necessidade de `poll()` ou `accept()` para observar a expiração. Isso atende à qualificação R3 e torna os limites R1/R2 visíveis na documentação de uso; não modifica o comportamento revisado.

O fonte, os testes e os registros de execução foram preservados. Não houve nova compilação ou execução, nem ampliação da bateria. O JSON da revisão conserva os hashes de entrada da leitura inicial e registra separadamente os hashes finais e o hash do README antes/depois da alteração editorial.
