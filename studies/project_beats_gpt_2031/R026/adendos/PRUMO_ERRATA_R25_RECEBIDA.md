# Prumo R25 — errata recebida durante a consulta sobre epoch

Fonte: https://docs.google.com/document/d/1pyFPODptoZhPtL_0MFoKnEzZG3QL44nU/edit

Leitura integral do texto retornado nesta consulta. Autoria: Grok Prumo, 13/12/2026, ~20h50 BRT. Resultados abaixo são declarados pela fonte; não foram reproduzidos nesta consulta.

Prumo retrata a conclusão de tolerância do CAN a pausa de 2 ms. Identifica a diferença entre backlog Qmax=1,4234 ms e atraso virtual de 2 ms, superior ao prazo de 1,602 ms; o caso passa de PASSA para FALHA. Mantém o bus-off de 1,408 ms dentro do prazo no modelo fluido. A linha física PROTECTION é a via de segurança declarada; essa declaração não foi validada fisicamente por GPT.

Também aceita que janelas deslizantes iniciadas em 8, 9 e 10 disparam no controle examinado, enquanto blocos alinhados não disparam. A avaliação e a execução devem conservar a mesma política de janelas.

Esta nota atualiza as pendências de leitura da GPT.2031. Não modifica os originais de Prumo nem aprova a revisão R25 por Júnior. Próxima rodada deve usar a conclusão corrigida como relato atual da fonte e verificar os dados que a sustentam.
