# RAP1 C18 — identidade da fonte, acesso e contrato da função objetivo

13 de dezembro de 2026. Autor desta auditoria: GPT, subagente `rap1_c18_r024`.

## Resultado desta passada

O texto integral de **Optimization of TSV Array Based on Mathematical Model for HBM3**, Yen-Tung Chen, Yu-Ying Cheng e Tzong-Lin Wu, EPEPS 2024, páginas 1–3, DOI `10.1109/EPEPS61853.2024.10753705`, **não foi obtido nem lido**. A identidade bibliográfica e o resumo foram confirmados em fontes primárias. O link Download do laboratório leva a uma página que pede senha; nenhum método de contorno foi tentado. O registro público NTU contém metadados e resumo, sem PDF apresentado. Duas referências de bitstream encontradas no HTML foram verificadas: uma miniatura e um arquivo de licença, não o artigo.

Esse resultado fecha a investigação de acesso desta passada; mantém aberta a lacuna de leitura integral. Não foram inspecionadas imagens das três páginas do artigo. Não atribuímos aos autores as fórmulas do derivado RAP1 sem cotejo direto.

## O que as fontes primárias sustentam

O resumo descreve um modelo de array TSV baseado em teoria de linhas de transmissão multicondutoras (MTL), confrontado com simulação eletromagnética de onda completa. Descreve também um algoritmo genético que ajusta parâmetros TSV para reduzir a perda de inserção. O resumo não informa a função de fitness, as faixas geométricas, os materiais, as impedâncias de referência, a banda de avaliação nem a regra de agregação em frequência. Esses detalhes continuam não verificados.

Fontes: [registro NTU](https://scholars.lib.ntu.edu.tw/entities/publication/51fe7b3e-0bf8-487f-b15e-662316171641), [laboratório](https://www.ntuemc.tw/index.php?node=conference), [programa oficial](https://easychair.org/smart-program/EPEPS2024/2024-10-07.html), [IEEE](https://ieeexplore.ieee.org/abstract/document/10753705).

O endpoint observado do laboratório é [download com senha](https://www.ntuemc.tw/bridge.php?action=download_password&download_id=372). A página responde HTTP 200, mas isso não significa que os bytes do artigo tenham sido entregues. O corpo HTML tem 454 bytes e SHA-256 `9f02a341a549c10f4cb38ed7231949bb34793bf9414b6ba0fae404d562325d98`.

## O problema demonstrável no derivado

Os excertos do consolidado RAP1 (P223.L005–023; P226.L002–014) combinam três escolhas: minimizar o custo, escrever esse custo como `20 log10 |S21|` e usar `Fitness = 1 / Custo`. A incompatibilidade é algébrica e pode ser examinada independentemente de conhecer a geometria do artigo.

Para uma amplitude de transmissão `a = |S21|`, definimos explicitamente duas convenções:

- transmissão logarítmica: `g = 20 log10(a)`;
- perda expressa como valor positivo no caso passivo: `L = -20 log10(a)`.

No intervalo `0 < a <= 1`, melhorar a transmissão corresponde a **maximizar g**, ou, equivalentemente, **minimizar L** em uma frequência fixada. Minimizar g escolhe maior atenuação. Com `a=0,9`, temos `g≈-0,91515 dB`; com `a=0,5`, `g≈-6,02060 dB`. O mínimo entre esses g é a transmissão pior. Também maximizar `1/g` escolheria o segundo valor nesse exemplo, pois `-0,16610 > -1,09272`.

Mesmo após trocar para a perda positiva, `1/L` permanece indefinido em transmissão unitária, quando L é zero. Um seletor por ordenação pode usar diretamente a direção de otimização, sem divisão recíproca. Uma eventual transformação de fitness deve declarar domínio, zeros, valores não finitos e se mantém a ordenação relevante. Acrescentar um epsilon modifica a função e exige registrar esse parâmetro; não é uma identidade matemática.

Essas equivalências são pontuais em frequência. Funções diferentes, embora monotônicas ponto a ponto, não garantem a mesma ordenação depois de médias ou outras agregações em banda. Nenhuma agregação foi atribuída ao artigo.

## Amplitude, potência e normalização

S21 é uma razão complexa de amplitudes de ondas, com a porta de entrada indicada e as demais terminações especificadas. Nas condições declaradas de ondas normalizadas em potência e referências reais positivas casadas, a fração de potência transmitida é `|S21|²`, não `|S21|`. Por exemplo, amplitude 0,9 corresponde à fração de potência 0,81. Essa relação não deve ser transportada sem exame para uma comparação de potência entregue sob descasamentos diferentes.

O material oficial [TI Precision Labs](https://www.ti.com/content/dam/videos/external-videos/en-us/7/3816841626001/6216986280001.mp4/subassets/switches-and-muxes-understanding-s-parameters-of-high-speed-multiplexers-presentation-quiz_0.pdf) foi usado como apoio: páginas PDF 5 e 9 lidas e inspecionadas visualmente. A página 9 escreve a convenção de perda com sinal negativo antes do logaritmo, mas também apresenta gráfico S21(dB) com valores negativos. A página 5 contém uma matriz gráfica que repete S11 nas quatro entradas; não foi copiada como matriz correta. A documentação de fabricante também precisa de leitura crítica. O [menu Anritsu](https://dl.cdn-anritsu.com/en-us/test-measurement/ohs/10450-00017D/Measurement_Guides/TG.26.8.html) reforça a necessidade de registrar normalização e sinal, ao descrever a referência THROUGH e compensações de atenuação/amplificação.

## Contrato proposto para a integração

Registrar junto a qualquer objetivo de otimização: grandeza (`S21` complexo, módulo, potência ou dB), sentido de otimização, porta e impedância de referência, terminação das demais portas, frequência ou banda, agregação, domínio, tratamento de zero/não finitos e procedência da fórmula. Geometria, materiais, discretização, ferramenta EM e critérios de convergência são entradas ainda a recuperar do artigo.

`SIGN_EXAMPLES.json` e `.csv` conservam seis exemplos matemáticos, inclusive amplitude zero e unitária. `null` no limite logarítmico não significa valor físico zero: o status separado indica a singularidade. Esses cálculos não são reprodução de GA, simulação de TSV ou validação de RAP1. A falha de importação inicial de `requests` foi resolvida com `urllib.request`; não houve alteração de acesso ou credenciais.

## Continuidade

O próximo passo de C18 depende de uma cópia integral legitimamente acessível — no acervo, por acesso institucional já autorizado, ou por disponibilização do autor. As buscas no Drive desta passada foram de metadados/nomes e retornaram documentos relacionados ou coincidências textuais; não sustentam ausência global do artigo no acervo. C13/C14/C20 não foram reclassificados por este trabalho. O código e os dados de R023 permanecem inalterados.
