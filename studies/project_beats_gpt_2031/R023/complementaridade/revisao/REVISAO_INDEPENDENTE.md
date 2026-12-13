# Revisão independente — R023: complementaridade dos observadores

**Conclusão:** não foi encontrado erro material nos resultados para as premissas declaradas. A revisão confirma as classes, os valores de informação, o exemplo XOR, os pesos e decisões dos48 registros de ruído e os conjuntos dos48 casos de referência. Os **19 checks do produtor** permanecem19; esta revisão acrescenta **9 grupos de auditoria**, contabilizados separadamente. Não se soma19+9 como se fossem testes independentes da mesma espécie.

Foram lidos `REQUIREMENTS.md`, o código completo `observadores.py` e `results/RESULTS.json`. A auditoria não importa nem executa o produtor: lê seus artefatos e utiliza máscaras de bits, fórmulas fechadas e razões de verossimilhança como referências matemáticas. Os hashes dos arquivos revisados estão em `AUDIT.json`. O código e os resultados do produtor não foram alterados.

## 1. Classes e informação: conferir o que é observado

Em um mundo uniforme de16 estados, revelar k coordenadas binárias distintas deixa2^(4−k) estados em cada classe e informa k bits. As máscaras inteiras fornecem um oráculo direto para todos os conjuntos compatíveis registrados. Duplicar a ou apresentar1−a preserva a mesma classe; adicionar b e c a refina. Um canal derivado a XOR b não refina uma classe em que a e b já são conhecidos.

O alvo XOR tem uma propriedade específica: em cada classe de A isolado ou B isolado, os dois valores do alvo aparecem igualmente. No par A,B, o alvo é determinado. Portanto, os resultados0,0,1bit estão corretos para esse alvo e essa distribuição. Isso não significa que cada canal isolado informe zero sobre o mundo: A informa1bit sobre X, embora zero sobre a XOR b.

O bit d permanece indistinguível para A,B,C por construção das funções. O próprio exemplo A,B,C,D o torna observável. O modelo não sustenta uma conclusão de inacessibilidade universal ou uma impossibilidade metafísica de conhecer d.

## 2. Ruído:48 linhas não são48 ensaios igualmente prováveis

Cada um dos três cenários conserva2 valores verdadeiros ×8 padrões de erro =16 linhas. No cenário de erro inteiramente comum, só000 e111 têm peso positivo para cada verdade:4 linhas positivas e12 de peso zero. No total há **48 linhas,36 positivas e12 nulas**. Cada cenário tem massa exatamente1.

A probabilidade de falha da maioria com três erros independentes é:

\[
P_{\rm maioria}=p_1p_2+p_1p_3+p_2p_3-2p_1p_2p_3.
\]

Isso fornece7/250=2,8% para taxas10%,10%,10%; e26/125=20,8% para10%,40%,40%. Com erro comum de10%, todos erram juntos: repetir os canais conserva10%.

Para as taxas10%,40%,40%, a razão de chances favorável ao primeiro canal é9; cada outro canal contribui1,5. Como9>1,5², nem os dois canais fracos em conjunto superam a evidência do primeiro. A decisão ótima para esse modelo sempre acompanha o primeiro canal e seu erro é10%. Essa derivação confirma a decisão sem reutilizar o cálculo posterior do produtor.

As previsões registradas nas12 linhas de peso zero não estão identificadas por uma distribuição posterior condicional: o evento tem massa zero. A escolha convencional0 nessas linhas é inócua para o risco esperado, mas não deve ser narrada como uma inferência probabilística sobre uma observação possível no modelo. Os registros foram corretamente conservados.

## 3. Calibração: tamanho da classe não garante que a verdade esteja nela

Com b observado como1−b, a transformação correta conserva a verdade em16/16 casos e deixa4 candidatos. Ignorar a transformação também deixa4 candidatos, porém exclui a verdade em16/16 casos. A precisão aparente do tamanho da classe não revela essa falha.

Conservar ambas as transformações possíveis deixa8 candidatos e mantém a verdade em16/16 casos. Isso é uma representação por conjunto de possibilidades, sem probabilidades atribuídas às duas transformações; não deve ser apresentado como posterior Bayesiano estimado. A revisão conferiu todos os48 conjuntos, não apenas suas contagens.

## 4. Dois contraexemplos às generalizações indevidas

**Sem estacionariedade, um sensor sequencial pode montar uma observação inexistente em qualquer instante.** Considere X(t1)=0000, X(t2)=1100 e X(t3)=1010. Ler a no primeiro instante, b no segundo e c no terceiro produz011, enquanto os trios simultâneos foram000,110 e101. A equivalência do produtor usa o mesmo estado x em todas as funções: verifica uma identidade sob estacionariedade e referência conservada; não testa uma dinâmica física.

**Uma regra ótima para calibração incorreta pode piorar muito.** Mantendo taxas reais10%,40%,40%, mas acreditando nas taxas40%,10%,40%, a regra passa a escolher o segundo canal. Seu erro real é40%, contra10% do melhor canal e20,8% da maioria. A afirmação de que decisão ótima não piora depende de a distribuição usada corresponder à relevante e de o decisor poder ignorar informação adicional.

Esses contraexemplos não refutam o resultado do produtor, que declara ambas as condições. Eles mostram por que essas condições precisam acompanhar qualquer conclusão pública.

## 5. Figura e denominadores

`../figures/complementaridade_r023.png` e `.svg` resumem dois experimentos conceituais distintos: informação retida no mundo de16 estados e risco de decisão no modelo binário ruidoso. O terceiro ponto da linha de repetição é a extensão analítica da mesma partição de A; não foi apresentado como um caso adicional executado pelo produtor.

| Quantidade | Denominador ou alcance |
|---|---:|
| Mundo determinístico |16 estados distintos|
| Registros de observação |192 linhas:12 casos ×16 estados|
| Ruído |48 linhas ponderadas em3 distribuições distintas|
| Suporte positivo do ruído |36 linhas;12 linhas nulas conservadas|
| Referências |48 casos:3 políticas ×16 estados|
| Verificação do produtor |19 checks|
| Revisão independente |9 grupos de auditoria|

Os números não são taxas empíricas, medidas de capacidades animais, medidas de experiência subjetiva ou prova de Gödel. A contribuição efetivamente sustentada é mais precisa: diversidade de funções observadoras pode revelar distinções novas; repetição pode ajudar contra determinados erros; dependência, calibração, conservação dos dados e regra de decisão determinam o resultado.
