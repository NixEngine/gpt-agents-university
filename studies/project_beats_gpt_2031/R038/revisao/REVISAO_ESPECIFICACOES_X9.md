# Revisão suplementar das especificações X9

Foi feita leitura estática de `sqlite_schema.sql`, `postgresql_pgvector.sql`, `test_sqlite.py`, README, pré-registro, resultados e contratos JSON. O registro `LEITURA_EVIDENCIAS_SQLITE.json` identifica os arquivos por tamanho e SHA-256. Não foi aberto ou modificado o banco preservado; não foi repetida a suíte do produtor.

O DDL e o runner SQLite correspondem aos hashes do pré-registro, anterior à execução. Os 23 casos de `RESULTS.json` correspondem aos 23 registros de stdout; stderr está vazio. A inspeção do código confirma controles de versões, origens distintas com conteúdo igual, ocorrências distintas de um chunk, ponteiro ativo restrito à mesma origem, perfis distintos de mesma dimensão, comprimento dos vetores, ausência versus zero, rejeição de não finitos e rollback. Os dois rascunhos anteriores à execução foram preservados pelo autor. Os 23/23 são evidência do produtor cotejada pelo revisor, não outra execução independente de 23 casos.

As chaves `(profile_id, chunk_sha256)` e `(profile_id, dimensions)` preservam a identidade dos perfis. O perfil de produção depende também de modelo, revisão, pesos, pré-processamento, tokenizer e configuração; igualdade de dimensão não autoriza intercâmbio. Os schemas deixam as verificações semânticas e a checagem efetiva de bytes/hashes para o adaptador. Os vetores locais de três dimensões são fixtures sintéticos; o experimento não demonstra embeddings de corpus.

## Limite encontrado na proteção contra mutação

A versão SQLite lida instala triggers `BEFORE UPDATE` e `BEFORE DELETE` nas tabelas de fatos. No entanto, isso não equivale a vedação geral a SQL arbitrário. Um único controle em memória, preservado como `probe_sqlite_replace.py` e `SQLITE_REPLACE_PROBE.stdout.json`, verificou: `recursive_triggers=0`, UPDATE direto rejeitado, mas `INSERT OR REPLACE` substituiu o registro. O controle usou uma tabela mínima própria, sem abrir o banco do projeto.

O autor foi avisado e incorporou ao SPEC a escrita exclusiva pelo adaptador sem `REPLACE`, DDL arbitrário ou desativação dos controles. Na versão lida também não há triggers de imutabilidade em `schema_version`; o SPEC esclarece que esse é metadado administrativo. O comentário original no SQL que indica `active_revision` como único mutável foi mantido com o DDL executado; vale a qualificação documental. Não houve alteração do DDL depois da suíte. Este limite não invalida os casos efetivamente executados, mas impede apresentar o DDL como defesa completa contra toda mutação. Uma implantação com esse requisito precisa uma verificação específica do caminho de escrita e das permissões.

## Estado de implementação e orçamento

O PostgreSQL/pgvector está marcado como candidato não executado, em namespace novo. A execução SQLite não demonstra equivalência PostgreSQL. O DDL não escolhe modelo de produção nem cria índice ANN antes de conhecer perfil e dimensão. A consulta comentada diferencia explicitamente operador L2 de cosseno e produto interno.

`resource_proposal.json` está marcado `proposal_not_applied`, com hardware relatado pelo usuário. Os seis itens de planejamento somam 128 GiB, incluindo cache de sistema recuperável; essa soma não é uma reserva medida nem garante que todo conhecimento cabe na RAM. UUID das GPUs, memória disponível, picos e condições de parada permanecem condições de admissão.

Os orçamentos são separados por GPU, com teto inicial de 9 GiB por dispositivo e margem exigida antes de admitir o próximo lote; não existe pressuposto de um pool automático de 24 GiB. Nada nesta revisão verifica VRAM efetiva, ECC, CUDA, temperaturas, potência ou vazão da X9. O esquema de recibo é estrutural e exige evidências para execução declarada; não é atestado independente do equipamento.

O SPEC final foi lido integralmente e conserva esses limites. Sua qualificação do catálogo como metadados, sem SHA-256 de conteúdo ainda não adquirido, evita confundir descoberta com ingestão. Seus números de catálogo são atribuídos à frente coordenadora; não foram recontados nesta revisão. As fontes públicas citadas pelo autor não foram buscadas novamente nesta revisão suplementar.

**Conclusão suplementar:** o material pode ser publicado como núcleo executável SQLite e especificações de implantação ainda pendente, acompanhado do limite de mutação acima. Ingestão integral, serviço de busca, modelos, integração PostgreSQL e simulador CPU/GPU exigem execução e recibos próprios. Não foi verificada completude de todos os documentos da BVG.
