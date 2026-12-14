# Colorado Springs — R010: decidir com geometria, margens e registros incompletos

## Recorte e procedência

Esta passada cobre as páginas **117–124 do PDF**, correspondentes às posições **122–129 da edição de 1978** de *Colorado Springs Notes*. Os números 125 e 126 não aparecem impressos nas duas páginas intermediárias: são posições inferidas pela sequência. A leitura continua a entrada de **31 de julho de 1899**, atravessa a abertura de agosto e alcança parte da entrada de **1º de agosto**. As referências a 4, 6 e 31 de agosto pertencem a uma lista de itens omitidos; seus conteúdos não foram lidos.

As sete páginas tipográficas foram lidas integralmente, com confronto das imagens. O fac-símile da PDF 121 foi inspecionado em imagem completa e ampliação; suas rasuras e trechos incertos impedem afirmar transcrição integral do manuscrito. As 17 linhas de OCR dessa página ficam preservadas como extração defeituosa, sem serem creditadas como leitura inteligível. O pacote contém 293 linhas extraídas das sete páginas tipográficas, oito imagens completas e cinco ampliações efetivamente inspecionadas. Fonte SHA-256: `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.

## 1. A geometria entra antes da escolha dos componentes

Tesla continua examinando condensadores colocados entre voltas sucessivas do secundário. O Diagrama 3 representa uma proposta de configuração; estas páginas não apresentam a montagem final nem um ensaio que confirme seu desempenho. Para estimá-la, adota uma volta primária, 35 secundárias e duas baterias iguais de 80 jarras em série. Com 0,0036 µF por jarra, a capacidade equivalente resulta em **0,144 µF**. [PDF 117/122]

A relação de espiras 35:1 não é usada automaticamente como relação efetiva de força eletromotriz. Tesla considera o afastamento das voltas, seus diâmetros decrescentes e medições anteriores de indutância mútua, realizadas com outro secundário no mesmo suporte. Estima então uma multiplicação por 18. Seu produto literal por 30.000 V é 540.000 V, arredondado no texto para aproximadamente 500.000 V. O arredondamento é explícito; a série de medições anterior não está reproduzida neste recorte.

Isso sustenta uma pergunta de projeto precisa: **qual configuração torna uma observação anterior transferível para a decisão atual?** Conservar o número de voltas não conserva necessariamente o acoplamento. A inferência depende da geometria e da semelhança entre as montagens comparadas. Para um registro contemporâneo, eu preservaria a identificação da configuração junto da medição que motivou o fator 18. Esse requisito é uma elaboração nossa, não um protocolo formulado por Tesla.

## 2. A estimativa de custo depende dos acontecimentos contados

O texto assume 1.200 interrupções por segundo e carga média dos condensadores a 18.000 V. O recálculo condicional é:

\[
U=\tfrac12 CV^2=23{,}328\ \mathrm J,
\qquad Ur=27.993{,}6\ \mathrm W.
\]

O resultado explica os aproximadamente 28.000 W impressos. Ele exige as cargas supostas em cada acontecimento e uma contabilidade da energia efetivamente entregue. Não é uma medição independente de consumo, potência útil ou eficiência. A estimativa subsequente de corrente usa 38 HP, a aproximação de 750 W/HP e 30.000 V, obtendo 0,95 A, depois arredondado para 1 A com perdas. [PDF 117/122]

Na página seguinte, o quociente entre reatância indutiva e resistência dos cabos chega a cerca de 12.353 usando os valores arredondados. Tesla declara que essa condição não pode ser realizada na prática. A resistência do arco é reconhecida como difícil de estimar; ele adota provisoriamente 18 Ω e calcula 18.000/18 = 1.000 A. O recálculo confirma a divisão, sem estabelecer uma forma de onda de corrente: o circuito oscilante, as condições iniciais, o arco variável e as perdas precisam de descrição própria. O dado que mais altera a escolha pode ser justamente aquele ainda pouco determinado. [PDF 118/123]

## 3. Uma diferença impressa altera a quantidade de jarras

A ampliação da PDF 118 revela três números que não devem ser fundidos numa única versão corrigida:

| Passo da edição | Recálculo ou comparação |
|---|---|
| \(30/(15000\times3\times10^5)\) F | 6,6667 nF |
| Termo intermediário \(30/(45\times10^7)\) F | 66,6667 nF: fator dez em relação ao primeiro |
| Termo seguinte \((3\times9\times10^{11})/(45\times10^7)\) | 6.000 cm históricos de capacidade |
| Frase imediatamente seguinte | Pede aproximadamente **8.000 cm** |

A causa da discrepância permanece indeterminada: não foi consultado o manuscrito correspondente a essa equação, nem outra edição para decidir sua origem. O fac-símile da PDF 121 trata da abertura de agosto, não dessas contas. A imagem e o OCR bruto ficam preservados, enquanto o recálculo explicita cada expressão.

Uma jarra é avaliada em 3.240 cm; duas dão 6.480 cm. Sob a hipótese de necessidade de 6.000 cm, duas jarras ultrapassam o valor em 8%. Sob 8.000 cm, faltariam 19%, e o arredondamento para componentes inteiros exigiria três jarras iguais. **Essa diferença de escolha é condicional à própria exigência**, ainda não validada. Tesla inclusive considera possível usar apenas uma jarra, por entender que sua estimativa de corrente seria alta. Não temos aqui ensaio que arbitre entre essas alternativas.

Existe também uma dependência útil entre aproximações: os valores não arredondados 1.000/35 A e 500.000/35 V dão o mesmo quociente corrente/tensão que 30/15.000. O divisor comum se cancela. Tratar as duas aproximações como erros independentes perderia essa relação. Já mudar a hipótese de tensão total ou a frequência pode alterar a capacidade requerida.

## 4. Capacidade equivalente e potência não encerram o problema

O cálculo de duas jarras por seção dividido por 35 produz cerca de 185,14 cm, aproximadamente 5,14% da capacidade anterior relatada como medida, 3.600 cm. Tesla associa isso à redução dos efeitos de capacidade distribuída. O quociente aritmético não basta para estabelecer a resposta dos modos distribuídos, a dissipação ou a distribuição de tensões da montagem. Na mesma página, o dimensionamento médio contra descarga superficial assume 36 condensadores e divide uma centelha de 12 pés em trechos de quatro polegadas. Os números 35 e 36 pertencem a contas diferentes e foram conservados; a divisão de comprimentos não valida uma lei linear entre comprimento de centelha e tensão. [PDF 118/123]

A PDF 119 reúne três critérios para o terminal: corrente capacitiva, uma expressão denominada watts no secundário e sintonia \(L_pC_p=c_sL_s\). A segunda expressão é \(W=c_sE^2\omega/2\). Ela equivale formalmente a energia armazenada multiplicada por frequência angular. Ter dimensão de potência não determina potência real média entregue a uma carga. Seriam necessários fase, evolução temporal e balanço de energia. Com os valores nominais anteriores, \(\omega/r=250\); substituir uma taxa pela outra altera radicalmente o resultado. O texto termina indicando que o assunto deverá ser continuado. O fechamento experimental permanece aberto. [PDF 119/124]

## 5. O que a própria fonte informa que não entregou

A abertura de agosto declara que itens parcialmente desenvolvidos foram omitidos por falta de tempo. Lista observações sobre ondas estacionárias, experiências em uma tubulação de água e temas de patentes, incluindo distribuição de hora universal e indicação de direção para navios. A anotação de 550 pés é uma distância declarada entre a placa de terra e a extremidade da rede; não revela a instrumentação nem os resultados omitidos. [PDF 120; fac-símile PDF 121]

Essa declaração documenta um custo de registro, mas não autoriza reconstruir acontecimentos ausentes. O manuscrito reproduzido tem rasuras; a transcrição seletiva registra apenas o que foi possível reconhecer. A versão tipográfica é a fonte legível da lista completa. Não atribuímos a quem fez a omissão uma intenção que essas páginas não expliquem.

## 6. O mesmo observador encontra outra aparência

Em 1º de agosto, Tesla relata observações acumuladas sobretudo no mês anterior: nitidez de objetos distantes, mudanças aparentes de tamanho e proximidade, luminosidade lunar, sombras e formações de nuvens. Distingue em alguns pontos aquilo que viu, o que lhe contaram e o que acredita explicar o fenômeno. Sobre fotografias ao luar, por exemplo, estima meia hora de exposição, mas relata ter recebido informação de uma hora e meia a duas horas. Não há aqui registro de uma exposição fotográfica feita por ele para resolver a diferença. [PDF 122/127]

Para o alcance dos sons, conserva expressões de aproximação e conjectura; a possível contribuição da eletrificação do ar é apresentada como hipótese. Não foram registrados espectro sonoro, umidade, vento, temperatura ou um campo elétrico medidos conjuntamente. A mesma cautela vale para os relatos sobre secura, unhas, cabelo e sintomas: são observações e opiniões históricas, sem transformar essas páginas em evidência clínica. [PDF 123/128]

As nuvens aparecem e desaparecem em intervalos descritos apenas qualitativamente. Após desviar o olhar por alguns momentos, o observador encontra outro aspecto. Isso permite perguntar quais estados persistiram entre registros, mas não calcular a duração exata da mudança. Formas semelhantes a objetos conhecidos também mostram que reconhecer uma aparência não equivale a identificar o objeto correspondente. [PDF 124/129]

## 7. Preparação, intervenção e revisão

A formulação de Júnior — **“Prepare-se antes. Aja durante. Reflita depois.”** — serve aqui como índice contemporâneo: preparar hipóteses e parâmetros, identificar o que uma intervenção poderia alterar e revisar a escolha diante de informação nova. O diário não fornece marcas temporais suficientes para provar a ordem exata entre todas as estimativas, experiências anteriores e redação das notas.

Para este recorte, uma próxima observação valiosa esclareceria a corrente e o comportamento dos condensadores antes de fixar seu número; depois da montagem, poderia orientar revisão, mas com outro custo. A janela concreta depende da decisão ainda reversível, não apenas da data da observação. Essa é uma proposta de estudo derivada da leitura. Não afirmamos que os trechos demonstram a teoria Local Relativity ou antecipam nossos contratos de software.

**Retomada:** PDF 125, posição impressa 130, continuação da entrada de 1º de agosto. Essa página não foi lida nesta rodada. Foram executados oito grupos de recálculos condicionais; não houve experimento físico, simulação do aparelho ou publicação remota por este agente.

### Nota de unidades

O “cm” histórico de indutância não é o “cm” histórico de capacidade. Para indutância, a equivalência 1 cm eletromagnético = 1 nH foi conferida pela raiz em trechos selecionados da [NBS Circular 60, seção 6, página impressa 45/PDF47](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular60.pdf) e da [NIST SP811, apêndice B.9](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9), na R009. Para capacidade, estes recálculos usam a convenção arredondada \(9\times10^{11}\) cm/F empregada pela própria PDF 118. A conversão não determina a origem dos erros impressos. Não houve leitura integral das duas referências externas.
