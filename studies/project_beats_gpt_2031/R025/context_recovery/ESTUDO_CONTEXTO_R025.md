# R025 — fragmentos pertencem a uma geração de contexto

13 de dezembro de 2026 · bancada GPT.2031. Modelo sequencial, sem atuadores.

## Problema reproduzido

No adaptador R023, desconectar ou trocar a sessão descartava fragmentos. A mudança de contexto invalidava a base e as pendências, mas conservava o buffer do parser. Reproduzimos a sequência: receber 19 bytes de um frame de 211 bytes em c1; mudar para c2; retornar a c1; adquirir nova base e concessão lógica; receber o sufixo antigo. O comando foi admitido e aplicado uma vez no modelo.

O registro está em [baseline/BASELINE.json](baseline/BASELINE.json) e os recibos completos em baseline/events.jsonl. Isso demonstra uma lacuna específica entre identidade do rótulo e história da aquisição. Não demonstra uma falha física de rede, de aeronave ou de robô.

## Contrato acrescentado

Cada aquisição de bytes informa a geração local de contexto capturada no caminho de entrada. O buffer pertence à sessão, origem, configuração, relógio, referência e geração. Uma alteração válida de contexto descarta o fragmento e as pendências, revoga a concessão, exige nova observação de base e incrementa a geração. Reafirmar o mesmo rótulo também cria uma nova barreira.

O método feed exige uma geração inteira não negativa. Fragmentos de uma geração anterior são recusados antes de modificar o parser atual. Assim, um sufixo atrasado não contamina o começo da mensagem nova. Uma reconexão usa sessão inédita e geração nova.

A geração é informação declarada pelo caminho de aquisição. O modelo não autentica quem a forneceu. O requisito de integração é que o rótulo seja capturado quando os bytes entram, e não substituído pelo rótulo vigente no momento em que a fila é consumida.

## O que a revisão encontrou

A primeira implementação passou 662 verificações próprias. A revisão independente encontrou um caso omitido: uma alteração direta para c2, detectada pelo método feed como divergência, não invalidava permanentemente o fragmento. Retornar diretamente a c1 permitia completá-lo.

A revisão inicial registrou 34/38 probes: quatro assertivas falharam por esse mesmo defeito. Foram preservados o código, os testes, os 4.775 recibos iniciais e a reprodução independente. Não apresentamos os testes próprios favoráveis como substituto desse achado.

A correção acrescenta um bloqueio persistente quando uma incompatibilidade é detectada. O adaptador descarta buffer e pendências, invalida a base e revoga a concessão. Restaurar o rótulo não apaga esse estado. Uma nova observação, isoladamente, também não libera o uso. É necessária uma mudança de contexto pela API ou uma reconexão válida; depois, nova base posterior à barreira e concessão explícita.

## Verificação final

O produtor final passou **667/667 verificações**, em **222 instâncias**, preservando **4.794 recibos**. O ensaio inclui todas as **210 posições internas de corte** do frame de referência, as quatro dimensões de contexto, reafirmação de rótulo, entrada inválida, pending antigo, parser falho, reconexão e continuidade nominal.

A revisão independente final passou **44/44 probes**, em 21 instâncias, com 245 recibos. Ela usa chamadas próprias à API como sistema sob teste; não reutiliza os testes do produtor. A revisão inicial e a final permanecem separadas.

O SHA-256 do código corrigido é 60cdaafe0a640873f0bc4d8b1f46565b6e58ac25e06213c2decaba2a8748d30b. Os módulos R021–R023 usados pela extensão foram copiados sem alteração, com hashes em VENDOR_PROVENANCE.json.

## Alcance

O bloqueio reage a uma incompatibilidade efetivamente observada. Se um chamador muda c1 para c2 e de volta a c1 inteiramente entre duas verificações, o adaptador não dispõe de um registro desse percurso. A revisão conserva esse caso como limite de observabilidade, em vez de alegar que a comparação de valores revela toda a história.

Também permanece possível mentir sobre a geração e entregar um frame antigo completo com o rótulo novo. Esse caso está incluído nos controles do produtor. A solução de procedência e autenticação não foi implementada nesta extensão.

O método receive direto continua fora do vínculo entre bytes e geração. Nenhuma propriedade desta API sequencial estabelece atomicidade concorrente, sincronização física de relógios, autenticação, verdade da observação externa ou autoridade de hardware. A continuidade demonstrada é a do contrato do modelo.

## Relação com a investigação

O mesmo nome pode representar configurações em momentos distintos. A proposta de complementaridade de Júnior, o transporte temporal R024 e as mudanças entre emissão/recepção em Tesla R006 convergem em uma necessidade de registro: a interpretação depende do modo, da época e do caminho de aquisição.

Próximo passo: representar a procedência do token na fila real e separar, por contrato, transição observada, transição autorizada e transição não registrada. Esse procedimento ainda não foi executado.

## Arquivos

[Requisitos](REQUIREMENTS.md), [implementação](context_recovery.py), [testes próprios](run_cases.py), [resultado final](results/RESULTS.json), [revisão independente](review/REVISAO_INDEPENDENTE.md). As pastas baseline, initial e review preservam a história da correção.
