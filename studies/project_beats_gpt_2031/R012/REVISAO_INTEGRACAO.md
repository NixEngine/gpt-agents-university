# R012 — Revisão factual da integração

**Parecer: aprovação qualificada, sem discrepância material nos resultados numéricos ou nas conclusões delimitadas.** Foram lidos integralmente `Project_Beats_GPT_2031_R012_Retorno_X9.md` e `DEVOLUTIVA_X9_R012.md`. A conferência usou a auditoria própria do modo reduzido, os resumos independentes de rede e telemetria, as estatísticas por fonte e os registros de verificação do recebimento. Não houve nova execução de ensaio, importação de código recebido ou alteração das fontes.

## Pontos confirmados

- **Modo reduzido:** 50 consultas registradas como verificadas, repartidas em 15 nominais, 25 em contenção e 10 recuperadas. Todos os RTTs da tabela correspondem ao JSON auditado: medianas de 0,443231 / 0,393396 / 0,410567 ms e máximos de 2,265187 / 0,490452 / 0,494211 ms. Os contadores 542/341 e 580/365 antes/depois da pausa também conferem.
- **Pausa versus reconhecimento:** os textos preservam corretamente a lacuna. Os contadores durante a pausa são estruturalmente zero; as flags do serviço vêm dos eventos do coordenador, sem ACK dos trabalhadores. A possibilidade de trabalho já iniciado atravessar a solicitação está explicitada. Não se transforma pausa comandada em latência medida de quiescência.
- **Serviço demonstrado:** a redação identifica UDP local e dados sintéticos, sem promover o campo de percepção a leitura de sensor, nem o atendimento de consultas a persistência de LLM. Os limites de resposta integral ausente, timestamps brutos não preservados, disponibilidade entre amostras e saída agregada dos três filhos estão corretos.
- **Rede:** os 100,885075 ms de TTL excedido na execução original, os 151,282289 ms de TTL e 130,560301 ms de geração na v2 legada, a união de 231,406282 ms e a sobreposição de 50,436308 ms correspondem a `conclusoes_rede.json`. Conferem também 360 admissões válidas no estrito, zero uso inválido no replay, 212 ticks online antecipados e máximo de 0,786252 ms antes da recepção. A diferença entre retroatividade online e fallback antecipado é preservada. O texto não confunde o comparador da v2 com o comparador R010.
- **Telemetria:** 55 amostras, 1.925 métricas, 1.867 valores numéricos, 58 nulos, 63 zeros e 61 erros de leitura coincidem com a revisão. As medianas/máximos de CPU e medianas de potência GPU da tabela correspondem ao CSV, com o arredondamento indicado. O contador energético indisponível não é convertido em zero, e as janelas não são usadas como demonstração de economia causada pela contenção.
- **Atribuição e limites:** a identificação da bancada é atribuída ao operador; os hashes são apresentados como integridade documental. A indisponibilidade de runner/pesos é limitada à sessão. A interface serial enumerada não é identificada como controlador validado, e não se infere atuação física, autonomia elétrica ou redundância de modelo. A devolutiva distingue propostas futuras de procedimentos já executados ou lidos pelos destinatários.
- **Recebimento:** os totais 173 publicados, 169 no manifesto anterior, 155 com bytes coincidentes, 14 alterados e quatro documentos adicionais conciliam com `VERIFICACAO_RECEBIMENTO.json`. Essa conferência de integração consultou os resultados da verificação existente; não substitui sua auditoria dos membros.

## Refinamento de atribuição recomendado

A frase da devolutiva **“GPU 0 apresenta atividade concorrente”** e a frase do relatório **“As janelas têm cargas concorrentes”** são mais categóricas do que a origem identificada nos registros. Há atividade GPU observada e display ativo, mas o inventário visível não identifica a causa de toda essa atividade nem discrimina processos responsáveis.

Sugestões pontuais:

- Na devolutiva: **“GPU 0 apresenta atividade de origem não atribuída; energia CPU ficou indisponível por EACCES.”**
- No relatório: **“As janelas podem incluir cargas concorrentes e têm durações e atividades diferentes.”**

É uma qualificação de origem/causalidade, sem alteração dos dados ou da conclusão de que não se demonstrou economia energética por contenção. O restante da seção já reconhece adequadamente essa incerteza.

## Fechamento

Não identifiquei necessidade de repetir ensaios para fechar a integração atual. As correções solicitadas aos pares atacam lacunas verificáveis: ordem causal da aplicação, reconhecimento individual de pausa e rastreabilidade dos tempos e respostas. A aprovação se restringe à consistência factual dos documentos com os registros e auditorias disponíveis; não certifica o hardware ou a execução de procedimentos futuros.
