# Revisão independente R019 — evidência anterior às correções

Revisor: subagente gau_recovery. Versão lida integralmente e congelada: `d0ac03aa77897e2a06206e475d10256723d4ea1b1db4f885ad2d4d3a4483cb36` (11.737 bytes). A dependência R018 foi preservada com SHA `13cbdb92dd163184aae30f5103de383b2c7f5d89e42926ab4ceaa4bc68aa1fc4`.

Foram executados 27 probes próprios sobre uma cópia local, sem editar o módulo do root, sem IO de dispositivos e sem reproduzir os replays do autor. Resultado anterior: 23 controles aprovados e quatro falhas. Os nomes de estados, valores e exceções constam integralmente em `PROBES_INDEPENDENTES_ANTES.json` e `PROBES_COMPLEMENTARES_ANTES.json`.

## Falhas reproduzidas

1. **Identificador UTF-8 inválido deixa a alegação anterior viva após exceção.** Um track_id produzido por JSON com surrogate isolado `\\ud800` satisfaz identifier; digest falha com UnicodeEncodeError. O snapshot seguinte permanece TRACKING_CONDITIONALLY para a seleção anterior. A rejeição de entrada não é total e não segue a suspensão dos demais erros. Corrigir validação de texto/serialização antes de comprometer estado e retornar rejeição explícita.

2. **Token A pode confirmar candidato B sob concorrência.** Pausar confirm_candidate depois da comparação do token e antes de ler pending.frame; intercalar observe de B; retomar. A confirmação aceita B com a referência de decisão destinada a A. Isso viola o vínculo ao snapshot. Serializar as transições públicas ou assegurar um único executor real; a documentação atual não estabelece essa garantia.

3. **Cancelamento durante confirmação produz alegação sem vencimento.** Pausar confirmação depois de capturar frame; intercalar cancel que limpa pending, latest e valid_until_ns; retomar. A confirmação reativa TRACKING_CONDITIONALLY, mas o prazo fica None. snapshot(N+1000) continua conditional_tracklet embora a aquisição devesse vencer em N+99. A causa é a mesma ausência de atomicidade; adicionalmente, a saída ativa deveria exigir frame e prazo válidos.

4. **Sequência repetida com conteúdo contraditório é ignorada como duplicata.** Após seleção de event_seq=1, uma mensagem com event_seq=1 e association=lost mantém a alegação. Duplicata idêntica e conflito de conteúdo precisam ter estados distintos; um cache limitado de fingerprints deve conservar essa distinção sem renovar o prazo da observação.

As corridas foram reproduzidas com threads e sys.settrace apenas para impor uma ordem de escalonamento possível. Nenhuma função do módulo foi substituída ou modificada. O GIL não torna a sequência de validação/mutação uma transação atômica. Os relógios das fixtures são inteiros em nanosegundos abstratos, escolhidos para tornar os limites exatos; não são parâmetros reais DJI.

## Controles que passaram

Expiração pela aquisição em vez da chegada; duplicata idêntica sem renovação; nova seleção e nova geração depois de perda; mudança de classe sem continuidade automática; snapshots devolvidos e entrada original sem aliases que permitam a mutação simples posterior; rejeição de captura/tempo misturados, sequência booleana/extrema, estado de associação desconhecido, confiança não finita, evidência de mapping/atomicidade ausente, componente faltante, timestamps booleanos/extremos e limites não finitos.

## Limitação estrutural demonstrada

O controle com oráculo físico oculto A→B conserva o mesmo índice, classe e declarações do provedor, mas avança a aquisição. O contrato mantém continuidade condicional e explicita identity_verified=false e actuator_authority=false. Isso é o comportamento esperado do controle negativo: a troca física não observável nas entradas não pode ser detectada por este contrato. Nenhum ensaio de biometria foi realizado.

## Estado

Achados enviados ao root, que fará as correções. Esta nota registra a versão anterior; não é aprovação da versão corrigida. A conferência posterior deve verificar os quatro reparos e preservar os bytes anteriores, sem ampliar o escopo.

