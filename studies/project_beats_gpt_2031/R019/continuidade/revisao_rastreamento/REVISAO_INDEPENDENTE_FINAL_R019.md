# Revisão independente final — contrato de rastreamento R019

Conferência encerrada em 13/12/2026, 12:33:51 UTC (09:33:51 BRT). Não houve edição do módulo do autor, publicação, contato com equipamentos ou IO de atuadores nesta frente.

## Resultado

As quatro falhas concretas da versão anterior foram corrigidas na versão inspecionada. **Oito probes dirigidos posteriores passaram, sem falha**. Esta conclusão refere-se à lógica local testada; não demonstra rastreamento físico, identidade de pessoas, autenticação do operador ou integração com DJI/X9.

| Artefato | SHA-256 |
|---|---|
| Módulo anterior preservado | d0ac03aa77897e2a06206e475d10256723d4ea1b1db4f885ad2d4d3a4483cb36 |
| Módulo corrigido inspecionado | 7f6cd5dc0cbe1edf72757457934566ac1384c677881bd013acb7fba709202c19 |
| Dependência R018 preservada | 13cbdb92dd163184aae30f5103de383b2c7f5d89e42926ab4ceaa4bc68aa1fc4 |
| Raw dos oito probes posteriores | f77c33c0c81fecf32299c094f5e00a70b52ebba3c503c8d91158c380535a23f3 |

## Conferência dirigida dos reparos

| Defeito anterior ou vínculo novo | Comportamento observado na versão corrigida |
|---|---|
| Surrogate Unicode isolado | Rejeição explícita, sem UnicodeEncodeError; alegação suspensa. |
| Repetição de event_seq com association contraditória | conflicting_payload_for_event_sequence; alegação suspensa. |
| Duplicata idêntica | Preserva o prazo original; expira quando a aquisição vence. |
| Corrida: token A e substituição por candidato B | Confirmação mantém o lock; candidato B espera. O token A seleciona A; a chegada posterior de B exige nova seleção. |
| Corrida: confirmação e cancelamento | Cancelamento espera a confirmação e depois limpa a seleção; não aparece alegação ativa sem prazo. |
| Token de instância anterior, com o mesmo scope | Nonce local diferente; token anterior rejeitado. O nonce não autentica nada. |
| Mudança de crop/rotação/calibração declarada em image_geometry_id | Scope incompatível; suspende e requer nova sessão/instância. |
| Oráculo físico oculto A→B com mesmos campos visíveis | Permanece apenas continuidade condicional, identity_verified=false e actuator_authority=false. A troca física oculta continua indetectável. |

Nos dois probes concorrentes, a execução foi pausada em pontos que antes permitiam a interferência. A posse do lock foi conferida, a operação concorrente iniciou em outra thread e permaneceu bloqueada até a liberação. O teste não substitui sincronização: observou a sincronização acrescentada pelo autor.

## Evidência anterior preservada

`PROBES_INDEPENDENTES_ANTES.json` e `PROBES_COMPLEMENTARES_ANTES.json` contêm 27 casos: 23 controles passaram e quatro falhas foram reproduzidas. A versão e scripts anteriores permanecem preservados no diretório desta revisão. Não foram reexecutados contra a versão nova como se seus resultados descrevessem o mesmo código.

A conferência posterior está em `pos_correcao/PROBES_DIRIGIDOS_APOS.json`, com script, fixtures próprias, cópias congeladas e manifesto. Os replays próprios do root não foram reproduzidos nem incorporados à contagem independente.

## Limites que permanecem explícitos

O cache de fingerprints cobre os últimos 128 eventos retidos. Eventos antigos fora desse cache são ignorados sem renovar o prazo; o contrato não afirma comparar seu conteúdo contra histórico já descartado. Os fingerprints comparam representações do conteúdo relevante e não fornecem autenticação. Identidade física, qualidade do detector, prova da associação do provedor, veracidade das declarações de atomicidade e mapping, e precisão do relógio permanecem entradas externas.

O consumidor deve chamar snapshot(now_ns) antes de usar a alegação e respeitar valid_until_ns. Suspender uma alegação não para uma aeronave ou outro equipamento. Não foi acrescentada biometria, comando físico ou autoridade de atuador.

**Estado da revisão:** fechada para os quatro defeitos identificados e os vínculos adicionais conferidos. Não há teste opcional pendente nesta frente.

