# Revisão independente do transporte histórico selecionado

**A recontagem confirma os números obtidos pela bancada principal:**800 emissões,745 recepções,725 sequências recebidas distintas,20 recepções adicionais por duplicação,75 descartes injetados no proxy e75 sequências emitidas sem recepção.

Escolhendo a primeira recepção de cada sequência pelo menor timestamp monotônico e exigindo que tanto `message.clock_domain` quanto `message.session` coincidam com `configuracao.session`, obtêm-se **624 primeiras recepções compatíveis dentro do prazo,100 compatíveis tardias e1 incompatível**. Dentro do prazo inclui igualdade com `expires_mono_ns`. A sequência715 tem a sessão esperada, mas `clock_domain=unrelated_clock_domain`; por isso não foi classificada temporalmente como válida. A partição fecha:624+100+1+75=800. As75 ausências correspondem às75 sequências de descarte do proxy.

Prazo válido é classificação temporal deste recálculo. Ele não implica admissão por todas as regras de geração, autoridade e modo, nem correspondência física do estado.

## Proveniência e limites

Foram lidos programaticamente apenas `emitter.jsonl`, `receiver.jsonl`, `proxy.jsonl`, `configuracao.json`, `resumo_transporte.json`, `processos.json` e o recibo externo. O JSON de resultado identifica e calcula o hash desses sete arquivos. O SHA-256 do ZIP indicado pelo recibo é `d8eba9566fedc61d66ded0a3699854fdc5d4426a51483c8a4e91a4489dc40428`; esta revisão não recalculou o hash do ZIP nem examinou seus325membros. Nenhum programa do pacote, ensaio de rede, replay ou modelo foi executado.

Há **divergência de proveniência a preservar**: o recibo externo atribui a realização à X9, mas `configuracao.machine` contém `executor_not_X9` e `resumo_transporte.X9_measured` é `false`. Os arquivos selecionados não permitem determinar a causa nem resolver qual afirmação descreve corretamente o ambiente. Não se presume fraude, reuso, erro de rotulagem ou outra explicação.

O conjunto selecionado não registra explicitamente início/cancelamento pré-envio por tarefa/pacote nem referência binária independente de estado válido solicitada para comparação. O ciclo narrativo recebido/assumido/iniciado/concluído no recibo não fornece esses eventos instrumentados. Os campos internos `conditions` e `semantic_violations` não são uma referência externa independente. Essa ausência é circunscrita aos arquivos examinados.

## Reprodução

Executar somente o código próprio `recontar_historico.py` produz `RECONTAGEM_INDEPENDENTE.json`. O script usa os registros como dados, não importa nem executa código recebido. A revisão fica separada da entrega TeslaR012, que permanece inalterada.
