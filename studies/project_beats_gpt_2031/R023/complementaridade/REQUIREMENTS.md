# R023 — requisitos anteriores à execução

Modelo finito próprio para investigar a hipótese de complementaridade dos observadores. Não modela espécies, experiência subjetiva ou uma prova de Gödel.

1. Mundo discreto uniforme X=(a,b,c,d), com quatro bits:16 estados. Observações determinísticas devem preservar seus conjuntos completos de estados compatíveis.
2. Duplicar a ou recodificá-lo por1−a não deve acrescentar discriminação. Acrescentar b e c deve refinar as classes. d permanece invisível aos três primeiros canais.
3. Um mesmo sensor com três configurações a,b,c, num mundo estacionário e com referência conservada, deve produzir a mesma partição dos três sensores simultâneos. Isso examina a necessidade de vários indivíduos, separadamente da necessidade de várias perspectivas.
4. Alvo T=a XOR b: cada bit isolado informa zero sobre T; o par informa um bit. Alvo observado e função observadora devem ser explicitados.
5. Erros binários: enumerar todos os resultados, com pesos racionais exatos. Três canais independentes p=0,1: erro de maioria0,028. Erro comum p=0,1: repetir não reduz erro. Canais independentes p=(0,1;0,4;0,4): maioria pode piorar para0,208; decisão ótima com taxas conhecidas não pode piorar o melhor canal.
6. Mudança de referência b→1−b: declarar a transformação, ignorá-la ou conservar a incerteza deve produzir resultados distintos. Precisão aparente não substitui cobertura do estado verdadeiro.
7. Guardar todos os estados, pesos e decisões, inclusive linhas de peso zero. Não realizar amostragem aleatória nem atribuir probabilidades empíricas aos exemplos.
8. A identidade de informação condicional refere-se a variáveis discretas com distribuição conjunta especificada e à retenção dos dados. Uma regra real de fusão pode perder informação.
