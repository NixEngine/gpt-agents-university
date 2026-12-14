# Revisão independente R033 — aquisição de registros arquivados por processo filho

## Parecer e resultado

O run único R033 preserva **12 tentativas, 12 processos filhos e 100 eventos**, com stdin/stdout/stderr completos, retornos dos processos e **24 snapshots**. A conferência independente confirmou **sete respostas válidas, seis admitidas até o prazo e uma válida tardia**, sem excluir cancelamento, erro, saída vazia, JSON malformado ou silêncio. Não foi executado outro run pelo revisor.

O caminho do consumidor mantém a fronteira central: **um pacote novo com um registro antigo não é uma observação física nova**. O modelo continua identificado por seu passo e seus segundos simulados; a criação alegada pelo filho, a recepção do observador e o uso são eventos distintos. Nenhum snapshot promove o registro a estado físico atual ou calcula idade física a partir de k·dt.

Foram aprovados **22/22 probes dirigidos às fronteiras novas** e **12/12 grupos de recontagem integral**. Não há divergência material pendente no run examinado. A suficiência refere-se a esse desenho finito, sem constituir validação geral de todo erro possível de processo/IPC ou uma estimativa populacional de chegada.

## Critérios, contrato e compromisso anterior ao run

`CRITERIOS_PREVIOS.md`, `PRECOMMIT_CRITERIOS.json` e o adendo R021 antecederam a leitura do contrato/código R033. O contrato, o plano de 12 pedidos e o oráculo foram examinados antes da execução; o parecer contratual e os hashes estão em `REVISAO_CONTRATO.json`.

Antes do run também confrontei os 12 seletores com as fontes R031. São **sete registros únicos de três CSVs**, com hashes de arquivos, tamanhos, linhas completas incluindo newline e todos os campos conferidos. `ORACULO_CONFERIDO.json` preserva essa comparação. Essa leitura não gerou novamente as séries nem executou o modelo numérico.

O predicado do estado-oráculo é `min_open_begin_geometry < 0.05`, aplicado ao **registro imutável da simulação**. O sinal solicitado é `outlet_increment_kg`, em massa por passo arquivado. O mesmo arquivo fornece a referência e o sinal; portanto, o confronto verifica correspondência e contrato, sem oferecer referência física independente.

## Recontagem completa

| Medida | Resultado independente |
|---|---:|
| Tentativas iniciadas e processos filhos registrados | 12 / 12 |
| Eventos brutos | 100 |
| Decisões no prazo e revisões de horizonte | 12 / 12 |
| Conclusões de stdout preservadas, inclusive vazias | 12 |
| Respostas com registro válido | 7 |
| Respostas válidas conhecidas até o prazo | 6 |
| Resposta válida tardia | 1 |
| Conclusões inválidas ou vazias | 5 |

As cinco conclusões sem registro válido correspondem a controles distintos: P08 encerra com stdout vazio e retorno 0; P09 é cancelado e termina com retorno −15; P10 declara erro pelo retorno 7, com stderr; P11 entrega 25 bytes de JSON malformado e retorno 0; P12 permanece silencioso até o horizonte e sua conclusão vazia só é observada depois da terminação. P12 não foi reescrito como uma saída vazia já conhecida no horizonte.

P05 entrega um registro válido depois do prazo, mas antes do horizonte. A revisão preserva essa recepção tardia sem convertê-la em consumo admitido no prazo. No JSON da revisão, `horizon_admitted` refere-se à admissão **pela política do deadline preservada no snapshot de horizonte**, não à existência de um registro válido tardio.

| Rótulo do registro declarado no início | N tentativas | K admitidas até o prazo |
|---|---:|---:|
| 0 | 4 | 3 |
| 1 | 7 | 2 |
| Rótulo suprimido por política | 1 | 1 |

Esses números descrevem a seleção artificial e seus controles. Não estimam uma lei física/populacional de chegada, independência de tentativas ou prevalência de estados no mundo.

O caso P06 merece precisão: seu campo de rótulo é null por controle previamente declarado. O arquivo do oráculo contém o registro e o predicado, dos quais se poderia calcular 0. Logo, trata-se de **rótulo suprimido por política**, não de inacessibilidade dos dados nem de incerteza física estimada. O consumidor conserva o null declarado e não o substitui pelo sinal recebido.

## Zero, null e interpretação do estado

P02 e P03 têm o mesmo sinal conhecido, `outlet_increment_kg="0"`. No caso 32, o passo 14931 tem abertura mínima `0.05005123030942149` e rótulo 0; o passo 14932 tem abertura `0.049987260338088424` e rótulo 1. Portanto, **zero de saída não identifica sozinho o limiar geométrico**. Os três zeros admitidos permanecem zeros, não null.

Probes próprios confirmaram que sinal null, sinal ausente, campo do registro alterado para null, bytes incompatíveis, hash de fonte divergente, seletor errado, JSON malformado, UTF-8 inválido e constante JSON não finita não são admitidos como sinal válido. Zero e ausência de um valor permanecem distintos.

## Fronteira R021 verificada no consumidor

O consumidor `validate_response` confere schema, identidade da tentativa/pacote, seletor, hash de fonte e linha, bytes da linha, registro completo, nome/unidade/valor do sinal e declarações de escopo. `validate_adapter(received)` rederiva essa validação a partir dos bytes e da referência; não confia apenas numa flag `valid=true` gravada no evento. O probe com bytes malformados e uma flag de validade forjada foi rejeitado.

O snapshot conserva `record_reference_scope=immutable_simulation_record`, o `model_event_time` original, `physical_current_state=null` e `fresh_physical_observation=not_demonstrated`. Os campos `child_claim_used_for_age` e `physical_age_estimated` permanecem falsos. Um pacote recente com os mesmos bytes não muda esses valores.

A alegação `packet_creation_claim` do filho tem domínio e época próprios. Uma alegação estrangeira estruturalmente qualificada pode permanecer no recibo sem ser usada para calcular idade ou atraso; um stamp sem qualificação ou com a forma de `model_event_time` é rejeitado. Não se cria offset entre relógios nem identificação entre segundos simulados e monotonic_ns.

## Observação, conhecimento e desfechos tardios

O instante de recepção representa leitura userspace que observa EOF de stdout. Ele não é o instante do primeiro byte no pipe, da chegada ao kernel ou de aquisição física do conteúdo. `recorded_time` representa ingresso/construção do evento no diário, antes da conclusão do fsync; `used_time` registra a emissão local do snapshot/classificação.

Um probe separou recepção anterior ao prazo e conhecimento registrado depois dele. Esse sinal permanece fora da decisão e também fora da lista de admissões pontuais na revisão posterior, embora a revisão passe a registrar sua existência. A igualdade exata ao prazo foi confrontada como fixture determinística, sem atribuir tal coincidência a uma observação do run.

Todos os 24 snapshots do run foram reconstruídos por um recorte independente de prefixo, tempo observado e tempo de conhecimento. A referência do registro, o sinal consumido, a lista de eventos conhecidos e as restrições de atualidade física concordaram com o bruto.

## História das correções e falhas do revisor

Na primeira leitura do adaptador, identifiquei o risco de confiar em `validation.valid/signal` sem rederivação dos bytes. O produtor adicionou a rederivação antes do run. Quando meu primeiro probe foi executado, essa mudança já estava presente; minha fixture ainda omitia `selector` e parou com `KeyError`. **Não foi uma contraprova executada contra a edição anterior**. O artefato registra explicitamente `counterexample_confirmed=false` e permanece em `historico_revisor/PROBE_INICIAL_FIXTURE_INCOMPLETA.json`, junto ao código realmente observado naquele instante.

A primeira execução do script completo da revisão também apontou o diretório-fonte um nível acima de `gpt2031` e parou antes dos probes/recontagem com `FileNotFoundError`. O script anterior e o diagnóstico foram preservados. A correção foi somente de resolução de caminho; nenhum arquivo do produtor foi alterado. A execução posterior confirmou 22/22 probes e 12/12 grupos.

Não se repetiu a suíte R032. A leitura da extensão confirmou a manutenção de cópia canônica na entrada/retorno e da exposição defensiva do histórico. A revisão concentrou-se nas novas fronteiras de processo, arquivo, stdout, referência e conhecimento.

## Cobertura e limites restantes

Foram lidos contrato, plano, oráculo, código do filho, código do adaptador e driver. A recontagem percorreu todos os 100 eventos, os registros-fonte selecionados, os 24 snapshots e os arquivos stdin/stdout/stderr/retorno dos 12 processos. A ordem durável antes de Popen resulta da sequência explícita `append`/fsync no código e da concordância dos eventos registrados; não se atribui a `recorded_time` o instante de conclusão do fsync.

O ensaio exercitou erro observado do filho, cancelamento, JSON malformado, silêncio e saída vazia. Não exercitou falha de criação do processo nem BrokenPipe durante escrita de stdin; o driver lido não recupera essas exceções por tentativa. Assim, a conclusão não é tolerância geral a falhas do sistema operacional/IPC. Esse limite não invalida a preservação do run completo examinado.

Hash encadeado demonstra integridade relativa aos compromissos preservados; não autentica o filho, boot, hardware, arquivo como medida física ou origem externa. Não houve nova execução CUDA, física, novo modelo ou novos 144.000 passos.

## Entrega e encerramento

- `revisar_integracao_r033.py`: probes e oráculo de recontagem próprios, sem iniciar filhos.
- `PROBES_INTEGRACAO.json`: os 22 resultados dirigidos.
- `RECONTAGEM_INTEGRAL.json`: 12 tentativas, contagens, 24 snapshots e verificação de todos os bytes.
- `ORACULO_CONFERIDO.json`: seleção e referência conferidas antes do run.
- `historico_revisor/` e compromissos prévios: erros próprios, versões e limites explicitamente preservados.

SHA-256 do bruto examinado: `67bfe7cf9cc6e07dba3a392413603c4c6a47bd68854327f1fb3a41c803d9240b`.

Suficiência atingida para esta integração finita: contrato confrontado antes da execução, fonte e referência verificadas, fronteiras novas exercitadas e único run integralmente recontado. Os resultados não fornecem inferência física adicional.
