# Falhas e correções da própria revisão

## Leitura exploratória inicial

Uma leitura auxiliar em Python tentou imprimir `x['event']` no diário R034. O campo correto é `kind`; a leitura terminou com `KeyError: 'event'` antes de produzir a listagem. Não alterou arquivos nem executou efeitos. A correção ficou restrita ao nome usado para imprimir a lista. Esta falha não é atribuída ao produtor, ao diário ou à máquina de estados.

## Rótulo de versão durante a correção concorrente

A revisão leu inicialmente o código que admitia quatro eventos legados e comunicou a lacuna. Quando salvou uma cópia local como `historico/validator_observado_v1.py`, o produtor já havia aplicado a correção. O hash efetivamente copiado e avaliado foi `2beb3d36b9a89c0adfad3366ffffc4e310ec12809a430fc60861ca48b1a88726`, da versão corrigida. Portanto `RESULTADO_R035_V1.json` registra 17/17 na versão **corrigida**, apesar do rótulo inicial do nome. Preservamos o artefato e esta correção; a versão vulnerável verdadeira, hash `db914a6487a86c8ef30fb4a75bdd065e5d3aeff68ed20a9cf3356ca83e31def4`, foi recuperada do histórico preservado pelo produtor para a contraprova dirigida. Nenhum resultado da versão vulnerável é inferido do arquivo rotulado incorretamente.

## Edição documental final

Uma tentativa de patch incluiu, no bloco do parecer, uma linha que pertencia ao guia de reprodução. A verificação de contexto rejeitou o patch (`Failed to find expected lines`); nenhuma mudança parcial foi aplicada. A correção separou os blocos pelos arquivos corretos. Não houve alteração de código do produtor nem repetição de verificações.
