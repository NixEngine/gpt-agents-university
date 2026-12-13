# Contrato local de rastreamento — R019

Este módulo qualifica a continuidade **condicional de um segmento de rastreamento**. Não reconhece pessoas, não autentica operadores e não controla aeronaves ou outros atuadores. `actuator_authority`, `identity_verified` e `selection_request_authenticated` permanecem falsos em todas as saídas. O movimento físico do fornecedor é desconhecido para este contrato.

## Executar a reprodução

Na raiz da rodada: `python3 rastreamento/replay_rastreamento.py`.

Usa apenas a biblioteca padrão do Python. O arquivo `contrato_observacao_r018.py` é a dependência R018 preservada, SHA256 `13cbdb92dd163184aae30f5103de383b2c7f5d89e42926ab4ceaa4bc68aa1fc4`, origem commit `9a32e5ac6728e14afd54c7905e74861ee390128f`, caminho `studies/project_beats_gpt_2031/R018/percepcao/contrato_v2.py`.

Os cenários são sintéticos. O limite de idade de 200 ms é um parâmetro escolhido para o ensaio; não é prazo de segurança medido para DJI ou GPT.2031. Entradas extraordinárias como NaN e surrogate Unicode isolado são representadas por etiquetas explícitas no JSON de resultados para preservar seu significado sem produzir UTF-8 inválido.

## Semântica local

1. `observe(event, now_ns)` pode produzir uma candidata, continuidade condicional ou suspensão da alegação. Não chama um SDK físico.
2. `confirm_candidate(token, decision_ref, now_ns)` recebe uma seleção explícita do chamador. O token precisa corresponder ao snapshot pendente e ainda válido. A referência de decisão é registrada, mas sua autenticidade não é demonstrada.
3. Cada seleção aceita gera uma nova geração e um novo identificador local de segmento. Reassociação após perda não preserva o segmento anterior, mesmo se o fornecedor voltar a emitir o mesmo índice.
4. `snapshot(now_ns)` deve ser consultado antes do consumo da alegação; `valid_until_ns` é um prazo finito baseado na aquisição. Não existe thread de expiração autônoma. Uma integração futura precisa aplicar o prazo no consumidor.
5. `cancel(now_ns)` cancela somente a seleção deste objeto de software. Não envia comando de parada a qualquer equipamento.

Estado de missão, confiança, índice do fornecedor, seleção e autorização não são um mesmo campo. O modo `isRunning` não produz aquisição nova. Valores iguais de caixa com novo contador podem ser legítimos; o código não chama isso de sensor congelado.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> UNSELECTED
    UNSELECTED --> SELECTION_PENDING: Observação qualificada
    SELECTION_PENDING --> TRACKING_CONDITIONALLY: Confirmação do snapshot
    TRACKING_CONDITIONALLY --> TRACKING_CONDITIONALLY: Aquisição nova e continuidade declarada
    TRACKING_CONDITIONALLY --> SUSPENDED: Perda, ambiguidade ou expiração
    SUSPENDED --> REASSOCIATION_PENDING: Nova candidata
    REASSOCIATION_PENDING --> TRACKING_CONDITIONALLY: Nova seleção e geração
    SELECTION_PENDING --> UNSELECTED: Cancelamento ou expiração
    REASSOCIATION_PENDING --> SUSPENDED: Expiração
```

O diagrama resume os caminhos principais; o módulo e a reprodução também tratam origem incompatível, cancelamento de seleção ativa e dados inválidos.

## Origem, tempo e geometria

O escopo contém sessão, fornecedor, boot/época da origem, câmera, época do stream, versão do modelo, mapa de relógio e identificação da geometria da imagem. Crop, rotação e calibração que mudem o significado das coordenadas exigem atualização da identidade geométrica. Mudança de escopo exige uma nova instância/sessão local.

Os quatro componentes `cx`, `cy`, `width` e `height` usam coordenadas normalizadas. Cada um passa pelo qualificador R018 e conserva identidade, aquisição, incerteza, unidade, processamento e limites declarados. Exige-se declaração de captura atômica, identificador de captura/frame e instantes/ incertezas iguais. Essa igualdade não prova fisicamente simultaneidade: a evidência de captura e do mapa de relógio continua externa. Ela é um requisito adicional ao frescor individual.

Um nome de relógio igual não prova erro comum nem autoriza cancelar margens de incerteza. Os inteiros de tempo são ns no domínio `0..2^63−1`; booleanos não são aceitos como inteiros. Um reset de origem requer nova época. Atraso na recepção não renova o instante de aquisição.

## Concorrência, callbacks e retomada

Os quatro métodos públicos são serializados por `RLock`. Checagem de token, captura da candidata, alteração de geração e confirmação pertencem à mesma operação; cancelamento não pode intercalar no meio dela.

O contrato conserva fingerprints semânticos dos últimos 128 eventos novos. Uma repetição idêntica não renova o prazo. Uma sequência já observada com conteúdo contraditório dentro dessa janela suspende a alegação. Eventos anteriores à janela são ignorados sem renovação, mas o histórico já descartado não pode ser comparado para detectar conflito. Essa limitação é explícita.

Cada instância recebe um nonce local novo. Mesmo que um chamador reutilize nomes externos, um token de uma instância encerrada não confirma outra. O nonce e os hashes vinculam registros; não substituem autenticação nem garantem identidade física. Os identificadores opacos variam a cada nova execução. A reprodução compara transições e invariantes; os resultados JSON conservam os identificadores exatos produzidos naquela execução.

O objeto de software é destinado a um chamador que respeite sua API; não é uma fronteira de segurança contra código Python que modifique diretamente atributos internos ou altere o módulo.

## Controle negativo de identidade

Um cenário possui um oráculo externo: o objeto real muda de A para B, enquanto índice, classe, caixa e declarações do fornecedor continuam coerentes. O oráculo não é fornecido ao contrato. O módulo não detecta essa troca e mantém somente `conditional_tracklet`, com `identity_verified=false`.

Esse resultado demonstra uma limitação. Não é evidência de que a associação tenha ficado correta. A taxa de aprovação do replay mede as expectativas do contrato, incluindo a explicitação dessa impossibilidade, e não acurácia de identificação de pessoas.

## Adaptadores físicos ainda ausentes

Não foi implementado um adaptador vivo DJI. Algumas APIs documentadas não fornecem todos os dados de aquisição, relógio e validade exigidos. O adaptador não deve fabricar esses campos, promover a última caixa quando `trackingState` é nulo, ou tratar sucesso de comando como evidência de aquisição. Para integração real serão necessários o modelo/SDK/firmware concreto, a proveniência das observações e testes físicos próprios.
