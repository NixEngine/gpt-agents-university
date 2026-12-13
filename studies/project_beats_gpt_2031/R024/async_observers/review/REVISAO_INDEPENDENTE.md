# Revisão independente — observações assíncronas R024

13 de dezembro de 2026 · revisão da bancada GPT.

## Resultado

Não encontrei erro material nos conjuntos, registros ou conclusões quantitativas do produtor sob as hipóteses declaradas. A revisão não importou nem executou `async_observers.py`. Usou máscaras inteiras e restrições fechadas sobre o estado final, além de reconstrução temporal reversa das hipóteses exportadas.

**12 grupos de auditoria passaram**, separados das **25 verificações próprias do produtor**. Foram conferidos os 256 conjuntos finais, as 768 observações, as 32 trajetórias geradoras e todas as 9.472 avaliações de hipóteses, inclusive as rejeitadas. A equivalência entre CSV e JSONL foi conferida nos cinco conjuntos exportados. Nenhum arquivo do produtor foi alterado.

## Reconstrução independente

A ordem de bits corresponde a pesos8,4,2,1 para a,b,c,d. A dinâmica principal inverte a e b duas vezes; portanto o estado final coincide com o inicial. As seguintes restrições resolvem diretamente os conjuntos, sem repetir o algoritmo de trajetória do produtor:

- Tempos/referências corretos: a,b,c finais ficam determinados; d permanece livre, produzindo dois candidatos.
- Interpretação assíncrona como simultânea: b é invertido indevidamente; ainda existem dois candidatos, mas nenhum é o estado gerador.
- Somente C conservado por prazo zero: c é conhecido e três bits ficam livres, produzindo oito candidatos.
- B e C aceitos por prazo1 mas tratados como atuais: b fica incorreto, c correto e a,d livres; quatro candidatos excluem a verdade.
- Tempo ou referência de B incertos: a,c ficam determinados e b,d livres; quatro candidatos conservam a verdade quando a alternativa geradora está incluída.
- Máscaras de a,b arbitrárias por passo: c permanece determinado; a,b,d ficam livres e restam oito candidatos.

Para conferir cada hipótese exportada, comecei do estado final candidato e desfiz somente as inversões posteriores ao instante de aquisição. Dessa forma obtive o valor previsto de cada canal, sua correspondência com o registro, a decisão de compatibilidade e a união dos estados finais. Também conferi a ausência de duplicação das chaves completas das hipóteses e a cardinalidade de cada domínio enumerado.

## Interpretação que os resultados sustentam

O ensaio distingue quatro aspectos: instante de aquisição, instante de chegada, referência e dinâmica. A idade pode ser correta enquanto a regra de uso ainda trata incorretamente um registro antigo como atual. Um dado antigo pode ser utilizável por propagação sob um modelo adequado. Nenhuma dessas proposições torna a idade irrelevante em outros sistemas.

Um conjunto pequeno de candidatos não garante que o estado real esteja nele. No modelo, o conjunto errado com dois elementos pode parecer tão preciso quanto o conjunto correto com dois elementos. A revisão confirma que o quarto bit continua aberto em todos os casos; não houve informação adicional criada por recodificação.

As alternativas de tempo e de referência sobre B são parcialmente redundantes: ambas podem inverter a mesma distinção binária. Por isso a combinação das duas incertezas mantém quatro candidatos no cenário específico, em vez de multiplicar automaticamente a cardinalidade.

## Contraexemplo adicional: família de modelos incompleta

A revisão acrescentou um caso independente. O mundo real evolui de0000 para1000 e permanece1000; os registros de A em0, B em1 e C em2 são000. A inferência admite apenas a família estacionária ou a inversão conjunta de a,b nos dois passos. A união de candidatos dessa família é {0000,0001,0100,0101}, que exclui o estado verdadeiro1000.

O problema é a omissão do processo gerador no conjunto de modelos admitidos. Conservar uma união de alternativas evita fechamento indevido somente na medida em que as alternativas relevantes estão representadas. O registro completo está em `COUNTEREXAMPLE_MODEL_OMISSION.json`.

## Alcance e pontos ainda abertos

As épocas são inteiras e compartilham o mesmo vocabulário; a lei de observação não contém ruído; os conjuntos de dinâmica e referência são declarados. O ensaio não aprende calibração, não estima deriva e não testa relógios físicos. As 9.472 avaliações são uma enumeração matemática finita, não ensaios físicos independentes.

A passagem para controle requer ainda política de decisão e representação de perturbações/modelos omitidos. O ensaio fornece uma base reproduzível para examinar essas perguntas, preservando a diferença entre compatibilidade observacional e autorização para agir.

O código de auditoria, seus resultados e os hashes ficam em `audit_independent.py`, `AUDIT.json` e `REVIEW_MANIFEST.json`. A figura resume alguns cenários sem converter as contagens16/16 e0/16 em taxas empíricas.
