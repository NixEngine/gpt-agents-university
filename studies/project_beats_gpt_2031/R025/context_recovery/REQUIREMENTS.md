# R025 — fragmentos e geração de contexto

Requisitos registrados antes da implementação.

1. Reproduzir no adaptador R023 a conservação de fragmentos durante mudança de configuração, incluindo retorno ao mesmo rótulo.
2. Nova classe isolada; preservar fontes e dados R023.
3. Associar o buffer ao contexto completo e a uma geração local crescente. A geração é declarada pelo caminho de aquisição; não é autenticação.
4. Toda mudança válida de contexto, inclusive reafirmação do mesmo valor, descarta fragmentos, pendências e base, revoga concessão e incrementa a geração.
5. Rejeitar geração incorreta, booleana ou ausente antes de alterar o buffer. Recusar mutação de contexto que não passou pela API.
6. Uma retomada exige nova base posterior à barreira e concessão explícita. Voltar ao rótulo antigo não restaura a base.
7. Reconexão usa sessão inédita e geração nova. Nenhum efeito físico é autorizado.
8. A alteração protege a composição de fragmentos pelo caminho feed. O uso direto de receive e a falsidade do rótulo fornecido não são resolvidos por esta extensão.
9. Testes dirigidos: todas as posições de corte de um frame; todas as quatro dimensões de contexto; retorno ao rótulo; mudança sem alteração de valor; entrada inválida; pending antigo; parser previamente falho; continuidade nominal; reconexão.
10. Preservar todos os recibos das execuções e distinguir reprodução do comportamento anterior de falha do novo produtor.
