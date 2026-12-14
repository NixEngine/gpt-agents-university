# R034 — efeito confirmado, efeito desconhecido e recuperação sem retransmissão

## Entrega e execução

Uma campanha única, previamente definida em contrato/plano e revisada antes do run, exercitou oito cenários locais em aproximadamente **7,61 s**. Foram registrados **84 eventos**, **oito started**, **seis finalizações** e **12 snapshots** (prazo/horizonte das seis tentativas completas). Duas tentativas têm interrupção de registro deliberadamente injetada. A campanha terminou com retorno0; nenhum cenário foi repetido.

O run_id efetivo é `R034-92034d82-fcd9-4506-afd0-7cc1a2cef713`, gerado por UUID. A CLI também aceita identificador explícito. Identificador e domínio/época são preservados, sem serem tratados como autenticação ou calibração. A observação continua referida somente a um registro numérico imutável; não houve GPU, nova simulação ou medição física atual.

## Cenários observados

| Cenário | Observação | Qualificação |
|---|---|---|
| S01 normal | Registro arquivado devolvido; filho saiu0 | Leitura do CSV existente pelo produtor R033 vendorizado |
| S02 executável ausente | FileNotFoundError, errno2, sem handle/PID retornado | Exceção real provocada por caminho deliberadamente inexistente |
| S03 stdin fechado | BrokenPipeError após marcador de fechamento | Erro real de escrita, sob controle declarado |
| S04 prefixo seguido de fechamento | Primeira chamada aceitou64 bytes; filho devolveu eco desse prefixo; segunda chamada falhou com BrokenPipe | Duas chamadas planejadas; não demonstra uma chamada retornando n menor que seu próprio buffer |
| S05 escrita sem leitura | Chamada aceitou bytes no pipe, sem ack de leitura; filho encerrado na limpeza | Sucesso de write não foi promovido a confirmação de leitura |
| S06 SIGTERM ignorado | Limpeza pediu terminate, esperou a janela fixada e usou kill; retorno−9 | Comportamento do filho deliberadamente configurado |
| S07 interrupção antes de write | Intenção persistida, chamada não realizada segundo oráculo do controlador | Diário incompleto; recuperação não usa esse oráculo |
| S08 interrupção depois de write | Intenção persistida, chamada retornou progresso, resultado não entrou no diário | Diário incompleto; recuperação conserva efeito desconhecido |

Sete handles de filhos foram obtidos e esses sete processos foram recolhidos pelo controlador que os possuía. S02 não teve handle retornado. Seu PROCESS_RESULT preserva o campo original `cleanup_child_confirmed_reaped=true`, cuja expressão também aceitava `proc is None`; nesse caso significa ausência de filho possuído ativo, **não** evidência de que um filho tenha sido recolhido. O derivado RESULTADOS_CENARIOS.csv separa `child_handle_obtained` de `owned_child_reaped` e conserva o bruto sem alteração.

Os cenários S07/S08 interrompem deliberadamente a **gravação do diário**, enquanto o controlador continua e limpa os processos. Não são quedas reais do host, powerloss ou crashes espontâneos. O oráculo e os arquivos finais do controlador preservam o que ocorreu no fixture; não são consultados pela recuperação para adivinhar o efeito.

## Antes e depois do efeito

started, spawn_intent, write_intent e cleanup_intent são persistidos antes das respectivas ações. Cada chamada write tem ID, offset, bytes pretendidos e resultado observado. Progresso confirmado significa o número que os.write retornou, e não bytes comprovadamente lidos pelo filho.

`recorded_time` é amostrado antes da persistência. APPEND_RETURNS.jsonl registra separadamente o instante observado depois do retorno de append/fsync, ligado a seq/hash. Ele é um limite observado após o retorno, não o instante exato em que o armazenamento físico se tornou durável. A ordem do programa posiciona esse retorno antes do efeito; a rodada não ensaia garantia física contra perda de energia.

O eco de64 bytes de S04 é evidência adicional separada do retorno de write. O consumidor preserva o conteúdo e a correspondência com o prefixo pretendido; isso não fornece autenticação externa do filho.

## Recuperação por leitura de prefixo

A recuperação lê o arquivo original, valida o prefixo em ordem e emite novos arquivos. Não cria produtores, não repete write e não tenta limpar processos por PID antigo. PID isolado não é autorização suficiente para atuar sobre um processo em outra sessão.

| Fonte de recuperação | Eventos validados | Tail preservado | Started confirmados |
|---|---:|---:|---:|
| Diário original |84|0 bytes|8|
| Cópia com últimos17 bytes removidos |83|985 bytes|8|
| Fixture com somente config+started |2|0 bytes|1|

No fixture truncado, o último registro inteiro não pôde ser validado. Seus985 bytes remanescentes foram preservados sem procurar um ponto posterior para retomar. Prefixo mais tail reproduzem exatamente cada fonte. O original não foi truncado nem reparado.

Na recuperação do original, **S07 e S08 têm a mesma conclusão relevante: W1 possui intenção registrada e efeito desconhecido**. O oráculo externo do controlador distingue chamada não realizada de chamada retornada, mas a recuperação não o usa. Isso torna concreta a diferença entre o ocorrido no ensaio e o que um prefixo isolado permite afirmar.

Um prefixo com started sem confirmação de criação é compatível com ausência de criação e com criação sem confirmação persistida. Ausência de write_progress também não demonstra zero bytes. O relatório não autoriza retransmissão automática em nenhum desses casos.

## Correções preservadas da recuperação

`recuperar.py` v1 vinculava uma flag de desconhecimento do denominador apenas à existência de tail. Isso era insuficiente para um prefixo limpo terminado em started. `recuperar_v2.py` acrescentou cobertura do plano; uma versão intermediária ainda podia interpretar coincidência entre planejados e started como completude. Essa versão e suas saídas foram movidas para `historico`, sem exclusão.

A v2 final distingue **oito previstos**, **started confirmados no prefixo** e **fechamento global não estabelecido**. Ela mantém `total_denominator_beyond_prefix_unknown=true`, `confirmed_starts_are_lower_bound_only=true` e `campaign_closure_recorded=false`. Um EOF limpo ou cobertura de8/8 IDs planejados não demonstra inexistência de outros eventos fora do prefixo. Na campanha controlada, o controlador observou seus oito cenários; a recuperação isolada não ganha esse conhecimento por adivinhação.

As correções criaram apenas novos derivados. Não houve nova campanha, novo filho, nova escrita de pedido ou retransmissão durante recuperação. Os relógios/épocas originais permanecem associados aos registros. A hora UTC de criação do relatório de recuperação é documental; não é comparada ao deadline antigo. Decisões ausentes não foram preenchidas retrospectivamente.

## Verificações e limites

As **38/38 verificações próprias** conferiram os84 retornos observados de append, os streams completos, progresso/ack do prefixo, erros provocados, escalada da limpeza, sete filhos recolhidos, os três prefixos/tails, ausência de efeitos repetidos e conservação da ambiguidade de S07/S08. A revisão independente tem critérios anteriores ao contrato e resultados próprios em `../revisao`. Contagens sobre os mesmos dados não são evidência física independente.

O driver tratou as falhas dirigidas de Popen e os.write e registrou a limpeza exercitada. Não é um supervisor geral: Popen pode demorar fora do deadline em certas plataformas, que aqui qualifica conhecimento e não garante tempo real rígido. Falhas de logging, exceções de cleanup fora dos fixtures e interrupção do host não têm um finally global que assegure recuperação/limpeza automática.

O validador lifecycle ainda não impõe uma máquina de estados completa nem todas as cardinalidades, por exemplo finalização duplicada. Hash encadeado não é autenticação e não prova completude por si. Esses limites permanecem explícitos; não houve nova campanha para ampliar a garantia.

## Reprodução

O README contém comandos para executar em diretório novo, verificar o bruto e recuperar sem efeitos. O único CSV necessário é case_32_steps.csv, já produzido/publicado na R031, com hash no plano. Os vendors R032/R033 permanecem intactos, identificados em vendor/ORIGEM.json. Nenhum arquivo R033 original foi alterado.
