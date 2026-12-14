# Parecer independente — R035

## Conclusão e alcance

Não identifiquei bloqueador material para publicar a versão examinada do perfil `R035.local-transitions.v1`, com os limites abaixo. O validador final, SHA-256 `2beb3d36b9a89c0adfad3366ffffc4e310ec12809a430fc60861ca48b1a88726`, correspondeu ao oráculo independente em **17/17 casos**. Mais **9/9 verificações dirigidas** demonstraram a abertura de um evento legado na primeira implementação, sua rejeição após a correção e a contenção de erros durante a inspeção de bytes.

Estas são verificações de arquivos e regras de registro. Nenhum filho da campanha R034, transmissão, modelo físico ou numérico foi executado novamente. O resultado não estabelece que os efeitos descritos nos registros aconteceram, que todos os registros foram encontrados ou que o estado físico seja conhecido.

## Critérios prévios e fontes

Os critérios foram fixados em `CRITERIOS_PREVIOS.md`, antes da leitura do contrato e do código novo, às 04:23:32 UTC de 14/12/2026. Hash: `fedbb728a3587a2a6708cf18f35fa39dfc2b8e69ef9691b110bce32056671e1f`. A leitura do contrato foi registrada às 04:26:23 UTC em `REVISAO_CONTRATO.json`, antes do confronto com o validador novo.

Foram examinados o contrato R035, o adendo que delimita os eventos legados, o código do validador e sua diferença para a primeira implementação, o validador e a recuperação R034, a camada R033 herdada e o diário R034 completo como controle de compatibilidade. As três dependências vendorizadas e o diário copiado conferiram por SHA-256 com as referências de origem declaradas: `CONFERENCIA_DEPENDENCIAS.json`.

O controle arquivado contém **84 eventos, 8 tentativas iniciadas, 6 finalizações locais e 2 tentativas incompletas**. A aceitação desse arquivo preserva esses estados; não converte as duas tentativas incompletas em falhas certas nem estabelece fechamento global. Hash do diário original: `c805f6c015b9d45a2a7785f5047036b5730e74c76ca73c6a5f0bcd5b803d4535`.

## Matriz independente

`gerar_matriz.py` produz as contraprovas a partir dos registros arquivados, usando implementação própria de JSON canônico e SHA-256. Nas contraprovas lógicas a cadeia é refeita: a rejeição deve decorrer da transição ou estrutura inválida. Há também um controle separado com hash corrompido. O original não foi modificado. Os bytes completos estão em `fixtures/`, e o oráculo em `MATRIZ_INDEPENDENTE.json`.

| Família examinada | Validador R034 | Validador final R035 |
|---|---|---|
| Diário integral; prefixo iniciado; escrita pendente; horizon sem finalização; pipe observado após saída do processo | 5 aceitos | 5 aceitos |
| Finalização prematura, finalização duplicada, stdout após finalização | 3 aceitos indevidamente segundo o perfil R035 | 3 rejeitados |
| Falha de criação seguida de sucesso; intenção de criação duplicada | 2 aceitos indevidamente segundo o perfil R035 | 2 rejeitados |
| Escrita sem processo; resultado repetido ou órfão; época ou execução incompatível; hash corrompido | 6 rejeitados | 6 rejeitados |
| Configuração com `data=[]`, JSON e hash coerentes | `AttributeError` fora da rejeição estruturada | Rejeição estruturada |

O resumo numérico da baseline mostra 12/17 coincidências de aceitação com o oráculo, mas isso inclui a rejeição acidental por `AttributeError`. Não se trata de 12 casos integralmente seguros: **cinco transições indevidas foram aceitas e um erro estrutural escapava do tratamento esperado**.

O positivo de pipe após `process_exited` é deliberado. A saída do filho não determina que todos os bytes dos pipes já foram observados. `received` fecha stdout neste perfil; `horizon` é um corte de conhecimento, e `attempt_finalized` é o encerramento local da tentativa. A gramática não deve confundir esses três fatos.

## Erro estrutural e recuperação

A contraprova `N11_config_data_list.jsonl` também foi passada à recuperação R034 original, em uma operação somente de leitura sobre a fonte. O resultado real está em `RECUPERACAO_R034_ERRO_ESTRUTURAL.json`: `AttributeError` escapou da função, o diretório foi criado, mas nenhum relatório, prefixo ou sufixo foi entregue. A fonte permaneceu intacta. O script e o traceback foram preservados.

Na versão nova, `inspect_bytes` devolveu rejeição estruturada na primeira linha e limite de prefixo zero para essa mesma entrada. Foram conferidos também o primeiro erro em stdout após finalização, com **12 eventos** anteriores válidos, e um prefixo com escrita pendente de **5 eventos**. Os limites calculados coincidem com o oráculo independente; os cortes conservam integralmente os bytes da fonte em prefixo e sufixo. As partições e relatórios estão em `inspecoes/`.

Os três resultados mantêm `global_campaign_completion=not_established_by_this_profile`, estado físico desconhecido e nenhuma autorização ou execução de efeito. As chamadas a `subprocess.Popen` e `os.kill` ficaram bloqueadas durante os probes; nenhuma foi tentada. Não se inferiu ausência de escrita, ausência de filho ou permissão de retransmissão a partir da incompletude.

## Abertura de eventos legados encontrada na revisão

A primeira implementação R035 ainda listava `request_written`, `termination_requested`, `cancelled` e `producer_error`, embora não modelasse sua semântica no perfil de transições R034. A revisão identificou que `request_written` podia ser aceito sem `write_intent` correspondente e sem aparecer no estado das operações de escrita.

A contraprova `D01_legacy_write_without_intent.jsonl` demonstrou a abertura no código preservado de hash `db914a6487a86c8ef30fb4a75bdd065e5d3aeff68ed20a9cf3356ca83e31def4`: cinco eventos aceitos, com o mapa `writes` vazio apesar do registro de escrita. O código final rejeita o mesmo evento como `unsupported_kind`. O produtor retirou os quatro eventos legados da gramática aceita e documentou o motivo em `../transicoes/ADENDO_ESCOPO.md`.

Essa exclusão delimita o perfil. Não demonstra que outro protocolo seja inválido; evita alegar transições que esta implementação não verifica. Código anterior, fixture completa e julgamentos antes/depois estão preservados. As 9 verificações dirigidas estão em `PROBES_FRONTEIRAS_R035.json`; não são nove novos ensaios físicos.

## Falhas e rótulos da própria revisão

Uma leitura exploratória usou `event` em vez do nome correto `kind` e terminou com `KeyError`. Foi corrigida apenas a leitura, sem alteração de fontes.

Houve também uma corrida de rotulagem: após a leitura inicial e o aviso sobre os eventos legados, o produtor corrigiu o código antes de a revisão salvar sua cópia. O arquivo local chamado `historico/validator_observado_v1.py` já contém a versão **corrigida**, hash `2beb3d36…`; por isso `RESULTADO_R035_V1.json`, apesar do nome, é o resultado **17/17 da versão corrigida**. A versão vulnerável verdadeira foi obtida do histórico preservado pelo produtor e foi a usada na contraprova dirigida. `FALHAS_DA_REVISAO.md` registra a distinção. Nenhuma aprovação da versão vulnerável foi inferida de um teste da versão corrigida.

## Limites materiais mantidos

- O perfil valida precedências locais e certas condições de encerramento. Aceitação lógica não prova ordem ou duração físicas, leitura dos bytes pelo filho, autenticidade, completude do acervo ou atualidade do conteúdo arquivado.
- Não há encerramento global da campanha no esquema. EOF limpo, número esperado de tentativas ou finalizações locais não suprem esse registro.
- A referência temporal continua local e herdada; identidades de execução e época são verificadas, sem inventar calibração entre sessões ou com o tempo do modelo. Um identificador de execução não fornece deduplicação global nem autenticidade.
- A validação semântica dos conteúdos de `attempt_finalized.result`, de alegações em `child_ack` e de offsets de chunks continua parcial/herdada. A correção da máquina de estados não deve ser apresentada como validação completa desses conteúdos.
- Não há marcador de EOF de stderr no esquema legado, logo não se demonstra drenagem completa de stderr pelo diário.
- `validate_event` pressupõe histórico anterior já validado; `inspect_bytes` é a entrada examinada para bytes não confiáveis. A matriz não é fuzzing amplo, prova formal ou garantia contra toda entrada hostil.
- A CLI de `validator.py` grava e imprime o relatório, mas uma rejeição registrada como `accepted=false` não implica código de saída diferente de zero. Quem consumir a CLI deve examinar `accepted` e `failure` no relatório; ela não fornece, nesta versão, um gate de aceitação baseado somente em exit code. Esta constatação decorre da leitura do caminho principal, sem nova execução.
- As falhas de limpeza e de criação do sistema operacional não foram executadas de novo. Os resultados R034 são a fonte arquivada, não novas observações desta rodada.

O produtor registra separadamente 16/16 comparações em sua matriz de quatro positivos e doze negativos. Li esse resumo e o confrontei com o escopo; não o somei aos 17 casos independentes nem repeti sua bateria. Parte da cobertura coincide.

## Artefatos e suficiência

`avaliar_matriz_r035.py` preserva os julgamentos por caso e os hashes de código/entrada. `probe_recuperacao_baseline.py` conserva a falha do recuperador antigo. `probes_fronteiras_r035.py` guarda a contraprova legada e os três cortes de inspeção. As dependências e o original R034 conferem, as correções concretas foram confrontadas e os limites restantes estão explícitos. A revisão pode ser congelada sem nova campanha ou extensão de testes.
