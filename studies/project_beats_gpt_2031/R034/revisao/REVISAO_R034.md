# Revisão independente R034 — efeitos de processo, escrita e recuperação

## Parecer

A revisão confirma **84 eventos, oito tentativas registradas, sete filhos criados e seis tentativas com finalização registrada**. S07 e S08 permanecem deliberadamente incompletas no diário. Foram preservados os bytes pretendidos, stdout/stderr, retornos dos processos, exceções e recibos observados depois do retorno de append/fsync.

A recuperação conserva a distinção necessária: **um evento ausente não prova um efeito ausente**. Ela não cria processo, não repete escrita, não limpa PID antigo e não inventa decisão ou fechamento. O original e o sufixo não verificável ficam intactos. A edição final de recuperação v2 também evita inferir denominador completo a partir de EOF limpo ou de igualdade com o plano.

No escopo finito examinado, não há impedimento material pendente. Há limites explícitos de schema/FSM, identificação global e tratamento geral de falhas do SO; esta conclusão não os elimina. Nenhuma campanha adicional foi executada pelo revisor.

## Critérios e cobertura

Os critérios e o adendo sobre prefixos indistinguíveis foram fixados antes do contrato/código/run. O contrato e os oito cenários foram lidos antes da campanha; `REVISAO_CONTRATO.json` registra os hashes e a qualificação de que recuperação não deve usar o mode/ID do cenário como oráculo de efeitos.

Foram lidos `lifecycle.py`, `recuperar.py`, `recuperar_v2.py`, `driver.py` e `child_control.py`. A recontagem independente percorreu todo o diário, a trilha de 84 retornos de append, os oito conjuntos de arquivos por tentativa, o oráculo separado do controlador e os derivados de recuperação.

| Camada | Resultado | Limite |
|---|---|---|
| Cinco fixtures sintéticas de recuperação | 18/18 verificações | Não são novas falhas reais de processos |
| Recontagem integral da campanha | 16/16 grupos | Uma única campanha, sem estimativa de frequência populacional |
| Correção final v2 | 10/10 verificações dirigidas dos derivados | Sem repetir campanha ou efeitos |

Os grupos se sobrepõem e não devem ser somados como experimentos independentes. Os probes de recuperação interceptaram Popen e kill para falhar se fossem chamados; nenhum foi chamado.

## O que aconteceu em cada cenário

| Cenário | Evidência observada | Interpretação delimitada |
|---|---|---|
| S01 | Produtor normal do registro arquivado | Aquisição local de dados simulados, sem renovação física |
| S02 | `FileNotFoundError`, errno 2; PID e retorno null | Falha real provocada por executável deliberadamente ausente |
| S03 | Marcador de stdin fechado e `BrokenPipeError`, errno 32 | Falha real de escrita provocada pelo controle local |
| S04 | Primeira chamada pediu e aceitou 64 bytes; eco separado desses bytes; segunda chamada falhou com EPIPE | Prefixo de uma requisição seguido de falha; **não** short write de uma única chamada |
| S05 | `os.write` retornou 281 bytes; nenhum ack de leitura | Retorno de escrita não comprova consumo pelo filho |
| S06 | Intenção de terminate, depois kill; retorno observado −9 | Controle que ignora SIGTERM e exige escalada de limpeza |
| S07 | Diário para após intenção; oráculo separado registra que write não foi chamado | Interrupção de registro **injetada**, não queda espontânea observada |
| S08 | Mesmo tipo de fronteira sem confirmação no diário; oráculo separado registra retorno de 281 bytes | Interrupção de registro **injetada** depois de efeito possível/observado pelo controlador |

O controlador limpou os processos que possuía; a recuperação não participou dessa limpeza. A revisão consultou o oráculo para comparar os controles, enquanto `recover` recebeu somente o diário. S07 e S08 continuam com W1 de efeito desconhecido na recuperação do original, apesar de o controlador saber que as histórias foram diferentes.

**Qualificação do campo de limpeza em S02:** o bruto contém `cleanup_child_confirmed_reaped=true` porque a expressão do driver também aceita `proc is None`. Nesse cenário não houve filho observado a recolher; o campo significa que não resta filho possuído vivo. O original foi preservado e a conclusão correta é **sete filhos criados/recolhidos**, não oito.

## Persistência antes de efeitos e contagem dos bytes

A ordem do código coloca started e intenções antes de Popen, os.write e terminação. A trilha `APPEND_RETURNS.jsonl` registra, por sequência/hash, uma amostra de tempo depois do retorno de append/fsync. Todos os vínculos conferiram; esses retornos precedem os resultados observados das operações correspondentes.

Isso é evidência da ordem implementada e dos retornos observados, sem afirmar garantia física universal de armazenamento. `recorded_time` continua anterior à conclusão do fsync. Não foi renomeado como instante de persistência concluída.

Os bytes de cada `write_intent` coincidem com o segmento correspondente do pedido completo preservado. Os 64 bytes de S04 coincidem com o eco registrado pelo filho. O retorno de os.write e esse eco continuam sendo evidências distintas. O contador de bytes confirmados é a soma dos retornos conhecidos; zero nesse contador não prova que nenhum efeito ocorreu numa fronteira sem confirmação.

## Recuperação do prefixo e proteção contra inferências retroativas

As fixtures próprias confrontaram: started isolado; intenção de escrita sem resultado; retorno de 64 bytes sem ack; última linha truncada; hash inválido seguido de outra linha. O parser parou no primeiro problema, sem procurar um ponto posterior para retomar a cadeia. Em todos os casos, original, prefixo e sufixo permaneceram byte a byte preservados.

Duas recuperações do mesmo prefixo tiveram IDs de recuperação diferentes e a mesma conclusão conservadora sobre efeitos. A época antiga foi conservada; não houve cálculo de duração entre ela e a recuperação atual. Não foram fabricados snapshot, sequência ou finalização.

No derivado truncado da campanha, foram preservados **83 eventos verificáveis e 985 bytes de sufixo**, sem alterar o original de 84 eventos. Uma intenção que exista somente no sufixo não verificado não é promovida a evento confirmado. O prefixo started-only conserva dois eventos e um started, sem provar ausência de criação ou escrita posterior.

## Correção do denominador e limite da primeira revisão

A recuperação v1 determinava a incerteza do denominador apenas pela existência de tail. Assim, um prefixo terminado em started, sem linha truncada, podia sugerir completude indevida. Minha primeira bateria verificou efeitos conservadores e preservação dos bytes, mas **não confrontou essa flag específica**. O produtor e a coordenação localizaram a lacuna; os resultados anteriores permanecem identificados.

Uma v2 intermediária comparou os starts com os IDs planejados. A edição final foi mais conservadora: o schema não possui `campaign_closed`, portanto nem EOF limpo nem oito starts previstos/confirmados demonstram denominador real fechado. A v2 final mantém:

- starts confirmados como limite inferior;
- contagem separada de finalizações registradas: 6 no original, 6 no truncado e 0 no started-only;
- `campaign_closure_recorded=false`;
- `total_denominator_beyond_prefix_unknown=true` nos três derivados.

Os 10 checks dirigidos confirmaram essa correção, a preservação exata de prefixo/tail e a manutenção dos efeitos desconhecidos. V1, a versão intermediária e os derivados anteriores não foram reescritos como se já contivessem essa conclusão. Nenhum processo, escrita ou campanha foi repetido.

## Limites prospectivos

O validador de lifecycle é parcial. Não constitui uma máquina completa de estados que impeça toda finalização duplicada ou toda transição posterior ao fechamento. Também não se exercitou uma short write de uma única syscall, todos os erros possíveis de limpeza ou recuperação segura de processos por PID antigo. Essas são fronteiras para outra rodada, não garantias obtidas desta campanha.

O run observado possui identidade `R034-92034d82-fcd9-4506-afd0-7cc1a2cef713`, distinta da época do relógio. Isso identifica o conjunto examinado; UUID/run_id não autentica host e não implementa registro global contra reutilização arbitrária de identidade por um chamador.

Estado físico permanece desconhecido. O registro de simulação, a criação/leitura atual e o relógio da recuperação não são intercambiáveis. Exceções reais provocadas localmente e interrupções de log injetadas não estimam taxas espontâneas de falha nem uma lei física de chegada.

## Entrega e encerramento

`probes_recuperacao.py` e suas fixtures preservam os controles dirigidos; `recontar_r034.py` e `RECONTAGEM_R034.json` preservam o oráculo da recontagem integral. `REVISAO_CORRECAO_V2.json` registra os checks da versão final. O revisor não alterou os originais R033 nem código/dados do produtor e não publicou arquivos externamente.

SHA-256 do bruto examinado: `c805f6c015b9d45a2a7785f5047036b5730e74c76ca73c6a5f0bcd5b803d4535`.

Suficiência atingida para esta rodada: critérios prévios, contrato confrontado, campanha única recontada, recuperação conservadora exercitada, correção dirigida e limites preservados. A continuação deve partir desses limites, sem repetir efeitos cuja confirmação permaneceu ausente.
