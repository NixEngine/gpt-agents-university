# R023 — revisão independente do adaptador de sessão

O código congelado, SHA-256 e16c9b00ce5683ef060c07f0865d34139a811566149aef51ed50b8963e68b1c8, foi examinado e recebeu36 verificações independentes do agente principal, em13 instâncias sintéticas. Todas as36 passaram na execução final. Os178 recibos completos dessa execução estão em events.jsonl. Nenhum código do adaptador foi modificado pelo revisor.

Os probes incluem fronteira inclusiva de idade, intervalo que cruza o prazo, duplicata que não rejuvenesce aquisição, snapshot conflitante, recuperação explicitamente posterior à lacuna, mudança de referência no uso, seis pontos de corte de um comando entre sessões e prefixo completo antes de quadro inválido. O estado de efeito é conferido separadamente do rótulo retornado.

## O que os resultados sustentam

Uma base adquirida em[1,2], consultada em12 com prazo10, tem idade em[10,11]. A rejeição correta é temporalmente indefinida: parte do intervalo ainda toca o prazo. O programa distingue esse caso de expiração completa.

O snapshot novo para recuperar uma lacuna deve ter aquisição estritamente posterior à barreira. Os testes de igualdade e anterioridade são rejeitados. Aceitar uma base explicitamente posterior não concede autoridade lógica; uma chamada separada continua necessária. A sequência de referência e a fase são declarações externas validadas por contrato, não observações físicas produzidas pelo adaptador.

As seis posições de corte[0,1,4,19,L−1,L] do mesmo comando não produziram efeito quando sua cauda foi reapresentada após mudança de sessão. A sessão anterior também não pôde ser reutilizada. Esses seis casos não enumeram todos os fluxos possíveis.

O prefixo válido anterior ao quadro inválido permanece disponível, mas não é aplicado automaticamente. A aplicação explícita satisfaz os gates locais; o parser permanece em falha.

## Erros do próprio harness preservados

A primeira passagem executou as verificações, mas o exportador do revisor buscou `a.events` em vez do atributo documentado `a.log`. O resultado dos checks e o snapshot do harness foram preservados; os recibos dessa passagem não foram gravados antes da exceção.

A segunda passagem exportou178 recibos e encontrou um literal esperado incorreto no harness: o programa retorna `ALREADY_APPLIED`, enquanto o teste esperava `DUPLICATE_ALREADY_APPLIED`. A verificação independente de que só houve um efeito já passava. Corrigiu-se somente o literal esperado, mantendo a exigência de efeito único. O snapshot, os35/36 resultados e os recibos dessa segunda passagem permanecem em run02_literal_mismatch/.

A execução final tem36/36 e178 recibos. Essas passadas repetem os mesmos casos; não são réplicas independentes nem se somam às83 verificações do produtor.

## Próximas questões concretas

O snapshot cobre fase e sequência de referência; não reconstrói todo o estado físico, leme ou exposição. Autenticidade, calibração, veracidade e observabilidade física da base continuam perguntas do sistema de destino. O código é sequencial e não demonstra atomicidade entre verificação e atuação concorrentes.

Mudanças de fonte ou relógio na mesma sessão mantêm monotonicidade de contadores. Uma origem reiniciada requer contrato adicional ou nova sessão. O buffer pertence à sessão, não a cada configuração; descartar fragmentos em toda mudança de configuração é uma possível política adicional, não uma propriedade já implementada.

O resultado fecha a integração lógica de buffer/sessão e um procedimento explícito de retomada. Não implementa controlador local, navegação sem GNSS ou estabilização física.
