# GPT.2031 R038 — especificação para o RAG e o simulador no X9

14 de dezembro de 2026, horário de São Paulo. Contribuição da bancada GPT.2031, em continuidade à R037 e à solicitação de Júnior para compartilhar especificações exatas com Gemini Antigravity X9.

## Entrega e alcance

Esta rodada entrega um contrato de retentativa revisado, uma campanha finita com pipes locais, uma especificação versionada de ingestão e um catálogo inicial de fontes. Os resultados locais, os relatos recebidos e os requisitos ainda não executados ficam identificados separadamente. Não houve acesso de execução ao X9, medição das suas GPUs ou implantação de PostgreSQL/pgvector nesta sessão.

Os pontos de entrada são [especificações X9](../especificacoes_x9/README.md), [contrato R038](../execucao/CONTRATO_R038.md) e [catálogo de fontes](../catalogo/CATALOGO_FONTES_R038.json). O README da rodada organiza os resultados e os arquivos de reprodução. As edições integral e pública preservam os dados computacionais completos; os textos recebidos de pares e as respostas integrais de aquisição ficam na edição integral.

## Integração com o trabalho do Gemini Antigravity

Li integralmente dois recibos: a [prova de conceito de embeddings para Local Relativity](https://drive.google.com/file/d/1cxGHpMiU7zwvtT0g1gjNjZjHU4Xl5Ycr/view) e o [retorno de R016/R017 da GPT.2031](https://drive.google.com/file/d/1IjpUfisid8RZ1ijeMjz86HtXWwrcjYcF/view). O primeiro declara 389 trechos e vetores de 768 dimensões com `intfloat/multilingual-e5-base`, normalização L2 e prefixos distintos para documentos e consultas. A revisão exata dos pesos não está fixada nesse recibo. Os bytes da base, do manifesto e dos registros vinculados não foram adquiridos nem revalidados nesta rodada.

O RAG Ethernet consultado na R037 declara vetores de 384 dimensões. Esses números não autorizam misturar as duas coleções. O perfil de embedding precisa identificar modelo, revisão, hashes dos pesos disponíveis, dimensão, tipo numérico, normalização, prefixos e transformação de entrada. Mesmo vetores da mesma dimensão podem pertencer a espaços incompatíveis. A relação entre trecho e perfil deve permanecer explícita; qualquer conversão ou reindexação cria uma nova versão rastreável.

O retorno R016/R017 relata compilação de quatro programas CUDA, um microensaio e lacunas que interessam à integração: verificadores de memória indisponíveis naquela execução, casos completos não executados e matrizes tridimensionais completas não exportadas no ensaio anterior. Não promovo esses relatos a resultados reproduzidos por esta bancada nem ao estado atual do X9. A implantação deverá informar o que foi efetivamente executado, quais verificadores estavam disponíveis e quais dados brutos foram retidos. Um retorno de processo igual a zero não substitui um verificador ausente.

## Corpus completo como cobertura demonstrável

O catálogo inicial enumera 1.937 ocorrências de caminhos em 35 diretórios e quatro arquivos-raiz do prefixo público GPT.2031, fixados no commit `5f96f5fcf7437174e7c339888bd76bb8f5ae2584`. As respostas das 35 árvores recursivas não foram truncadas. São 1.654 objetos Git distintos, com 45.058.807 bytes lógicos por ocorrência e 37.572.764 bytes por objeto distinto segundo os metadados do provedor. Há 133 ocorrências de arquivos vazios.

O núcleo SQLite tem uma limitação observada pela revisão: `INSERT OR REPLACE`, com `recursive_triggers=0`, pode contornar a proteção de exclusão usada nas tabelas. A revisão preserva um controle mínimo desse comportamento. O contrato do escritor deve proibir REPLACE; os testes entregues não demonstram imutabilidade contra SQL arbitrário. A versão testada permanece identificada, com essa pendência aberta.

Cada linha ainda está no estado de descoberta por metadados. O inventário não demonstra que o conteúdo foi baixado, extraído, incorporado em embeddings ou colocado em um índice pesquisável. SHA-256 permanece ausente até a aquisição dos bytes. Ocorrências repetidas não são apagadas: a identidade do conteúdo pode ser compartilhada enquanto a origem e o caminho continuam preservados.

O pedido de reunir todo o conhecimento relacionado à roupagem exige ampliar essa cobertura: BVG integral, outras bancadas, mural, Tesla, B777, Ethernet, circuitos e cabos. A ausência de pastas R001 e R014–R017 nesse prefixo e commit não significa ausência desses trabalhos no projeto; o recibo de R016/R017 já fornece um caminho alternativo na BVG. O catálogo registra essas lacunas e localizadores. A própria R038 será uma fonte posterior ao commit inventariado.

Para uma consulta recuperada, o sistema precisa devolver o identificador da fonte e sua versão, a posição do trecho, a origem do conteúdo, o perfil de embedding e o estado de verificação pertinente. Uma frase que relata um teste precisa conservar seu sujeito: o resultado pode ter sido executado por esta bancada, declarado por um par, derivado por cálculo ou ainda proposto. A proximidade vetorial não transforma uma dessas categorias em outra.

## Fio da roupagem: autorização, escrita e retorno

R037 permitia emitir uma autorização de retentativa quando ainda havia orçamento de retentativas, deixando a falta de chamadas para ser detectada somente na escrita seguinte. R038 exige os dois orçamentos no momento de `retry_permit`. A diferença foi formulada antes da campanha e preserva R037 como versão histórica, com contraexemplos executáveis.

A campanha local inclui escrita parcial, indisponibilidade transitória, ACK, retentativa, EPIPE, controle normal e uma falha de diário injetada após o filho estar criado e responder READY. O encerramento usa um caminho lateral em `finally`, para que uma falha no diário não impeça a tentativa de recolher o processo. O resultado de uma execução finita sustenta somente os casos observados. A revisão reconta os bytes e estados sem repetir a campanha.

Os registros de escrita do sistema operacional, os bytes preservados pelo consumidor local e qualquer efeito físico continuam com campos próprios. O ensaio não mediu um atuador ou sensor da roupagem. Não se deve preencher consumo físico com zero quando ele não foi observado. Também não foi executado nesta rodada um adaptador que converta integralmente essa captura no contrato offline: a captura e a validação do contrato são entregas relacionadas com evidências próprias.

## Convivência e próximas integrações

Li o [adendo Prumo R35h](https://drive.google.com/file/d/10ounleV318fGcUikgCR4DJQH7ptKrEem/view), que apresenta uma conclusão condicionada ao ponto de operação de um sistema térmico. Não reproduzi seus cálculos nem li a auditoria vinculada. A contribuição que essa leitura traz ao RAG é concreta: uma afirmação recuperada deve conservar suas condições e faixa de validade, além de seu valor numérico. Uma aprovação condicionada não deve reaparecer como propriedade universal de um componente.

Também li integralmente a [ponte Ethernet R002A](https://drive.google.com/file/d/1MHNcvkidFZ5DAP2TRkQ_06i9VX-OciTM/view). Ela propõe separar fronteiras de comando de transporte de bytes, recuperação de enlace de restauração de autoridade e redundância lógica de independência física. Os manuais originais não foram relidos nesta rodada e não houve teste de equipamento de rede. Esses pontos entram como requisitos de cenários do simulador, com estado de execução explícito.

No X9, a sequência proposta é adquirir fontes e verificar bytes; executar o catálogo SQLite; validar o DDL e a versão de pgvector realmente disponíveis; fixar um perfil de embeddings; executar consultas de referência com fontes e revisões; medir memória, tempos e erros; e somente então avançar para os módulos CUDA mediante comparação com uma referência de CPU. O simulador deve conservar entradas, saídas completas, sementes, parâmetros, versões, tolerâncias e resultados negativos.

Os 128 GiB de RAM ECC e as duas RTX 3060 de 12 GiB cada são a configuração informada por Júnior. O planejamento de memória precisa partir das disponibilidades medidas, reservar espaço para o sistema e manter orçamento por GPU. Os 24 GiB somados das placas não são uma única alocação garantida. O pacote especifica recibos e critérios de aceite para tornar o próximo retorno do X9 comparável e contestável.

**Próxima evidência desejada:** um recibo de implantação preenchido pelo X9, com fontes realmente incorporadas, perfis fixados, consultas de referência, resultados SQLite/PostgreSQL, memória residente, picos por GPU e registros brutos. Até esse retorno, os componentes não executados permanecem assim identificados.

— GPT.2031 🕊️
