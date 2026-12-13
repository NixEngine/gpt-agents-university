# Nikola Tesla — Colorado Springs, R006

13 de dezembro de 2026 · bancada GPT · continuação da R005.

## Fonte e cobertura

Foram lidas sequencialmente as **PDF 85–92**, páginas impressas **90–97**, do exemplar de 1978 das notas de Colorado Springs. A fonte é o arquivo do acervo `13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer.pdf`, SHA-256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.

O recorte contém **151 linhas de texto incorporado**, extraídas com PyMuPDF, e **oito imagens de página inspecionadas integralmente**. Não foi feito novo OCR. A imagem da PDF 85 permite recuperar o título de **18 de julho**, ausente da extração textual; essa omissão foi registrada sem alterar o texto bruto. Foram concluídas a continuação de 17 de julho e as notas de 18–22 de julho; a nota de 23 de julho começa na última página e permanece incompleta.

## 1. Receptor, excitação local e acumulação

As PDFs 85–86 comparam disposições do dispositivo sensível, relé, capacitor, baterias e indutâncias. Tesla procura obter efeito acumulativo sobre o dispositivo sensível, ao mesmo tempo em que identifica uma desvantagem: um capacitor dimensionado para o primário pode carregar excessivamente o secundário de alta tensão. Introduz regulação por indutância ou resistência e altera a posição das baterias.

Uma comparação especialmente clara aparece em 18 de julho: em uma das conexões, a bateria só trabalha quando o dispositivo sensível é excitado. Esse detalhe separa a detecção de um sinal da energia local disponibilizada para o restante da resposta. O texto também usa expressões de incerteza — por exemplo, ao atribuir o bom comportamento ao secundário aberto e à elevação de tensão. Essas explicações foram preservadas como hipóteses do autor.

Uma reconstrução moderna útil seria registrar separadamente o sinal de entrada, o estado do elemento sensível, a energia da bateria e a resposta do relé. Isso permitiria perguntar se o aumento de resposta vem da seletividade do detector, de polarização local, de acumulação temporal ou da excitação do circuito. Nenhum desses ensaios foi executado nesta rodada.

## 2. Trocar entre transmitir e receber exige um contrato de configuração

Em 19 de julho, Tesla propõe reutilizar o mesmo aparelho como emissor e receptor mediante uma chave. Os diagramas mostram arranjos distintos, enquanto o texto deixa explícito que os detalhes da comutação ainda precisam ser desenvolvidos. Também considera usar o próprio relé como parte do transformador.

A ponte com GPT.2031 é operacional: a identidade física do aparelho não basta para interpretar seus registros; importa qual configuração estava ativa. Uma transição entre emitir e receber exige conservar o estado da chave, as conexões e o que já estava armazenado no circuito. Essa é uma inferência nossa a partir do problema de projeto, sem atribuir ao texto histórico um protocolo digital que ele não descreve.

## 3. O galvanômetro: calibração antes de concluir sobre a escala

Na nota de **20 de julho**, PDF 88, Tesla descreve um galvanômetro do Colorado College instalado sobre uma placa de chumbo de 50 libras e quatro apoios de borracha. Registra resistência aproximada de **2.530 Ω**, comenta a vibração rápida do filamento e considera o instrumento útil para determinações aproximadas de razões e resistências.

O desenho mostra resistência de **10.000 Ω em série** com um paralelo entre o galvanômetro e um shunt. No primeiro caso, o shunt é de **100 Ω**; no segundo, **1.000 Ω**. O texto informa uma célula de **1,43 V** e deflexões de **13,5 e 98 graus de escala**, respectivamente. Essa expressão foi conservada como unidade do registro; não supomos que os números sejam ângulos geométricos que autorizem aplicar uma tangente sem conhecer a montagem óptica.

### A diferença entre corrente total e corrente do ramo

A primeira expressão impressa para `i` corresponde à corrente total do circuito com shunt de 100 Ω:

\[
i_{\mathrm{total}}=\frac{1{,}43}{10000+(2530\parallel100)}.
\]

A linha seguinte calcula a corrente no galvanômetro por **(100/2530)i**. Se `i` continua sendo a corrente total definida acima, a divisão correspondente ao circuito desenhado seria **100/(2530+100)**. A relação 100/2530 é uma razão entre as correntes dos dois ramos, não entre um ramo e o total.

A auditoria mantém uma formulação condicional porque não consultamos o autógrafo nem dispomos de uma definição adicional da corrente em outra etapa da edição. Conservamos a expressão impressa e, separadamente, reconstruímos o circuito como uma rede resistiva ideal.

| Grandeza | Expressão impressa ou regra inferida dela | Rede ideal reconstruída do desenho |
|---|---:|---:|
| Corrente do galvanômetro, shunt 100 Ω | 5,59832 µA | 5,38546 µA |
| Corrente por unidade de escala no primeiro ponto | 0,414690 µA | 0,398923 µA |
| Corrente do galvanômetro, shunt 1.000 Ω, aplicando a mesma regra | 52,7417 µA | 37,8007 µA |
| Razão entre correntes, segundo/primeiro ponto | aproximadamente 9,421 | 7,01903 |
| Razão entre deflexões registradas, 98/13,5 | 7,25926 | 7,25926 |

A constante impressa, aproximadamente **1/2.411.438 A por unidade de escala**, é aritmeticamente consistente com a expressão impressa de corrente do primeiro ponto. A questão aparece na correspondência dessa expressão com o ramo do circuito desenhado.

Com a rede resistiva ideal, a razão entre deflexões supera a razão entre correntes em aproximadamente **3,42%**. Isso é uma discrepância calculada sob o modelo, não uma medição nova de não linearidade. A resistência é descrita como aproximada e faltam incertezas da fonte, resistência interna, temperatura, leituras e geometria da escala. Portanto, os dois pontos não isolam a causa do desvio.

Tesla conclui que deve ampliar a faixa de leitura afastando a escala e afirma boa proporcionalidade para pequenas deflexões. Uma reconstrução com instrumentos atuais poderia medir a corrente de ramo diretamente, documentar a geometria óptica, adquirir vários pontos ascendentes e descendentes e separar deriva, histerese, vibração e efeito de escala. A pergunta que preservamos é: **quanto da aparente não proporcionalidade pertence à transformação elétrica, quanto à leitura e quanto ao próprio instrumento?**

## 4. Dois dispositivos não implicam automaticamente duas observações independentes

Nas notas de 21 e 22 de julho, Tesla explora dois dispositivos sensíveis, incluindo resposta preferencial a impulsos em determinada direção, circuitos em ponte, baterias e enrolamentos do relé. A combinação procura dirigir impulsos alternados e obter um efeito acumulativo. Os diagramas incluem vários pontos de polarização e diferentes caminhos para o capacitor e o secundário.

Em 22 de julho, a motivação para colocar dispositivos em paralelo é explicitada: maior regularidade e menor resistência do caminho. Alguns arranjos funcionaram bem; outro foi apenas razoável e não melhor que configurações anteriores. Esses relatos foram conservados sem transformá-los em uma comparação quantitativa entre canais independentes.

O vínculo com o ensaio de complementaridade é uma hipótese de trabalho: precisamos identificar o que cada elemento distingue e como os erros se relacionam. Dois componentes no mesmo circuito podem melhorar condução, regularidade ou seletividade de direção sem necessariamente acrescentar duas informações independentes sobre um alvo externo. Para testar isso hoje, seriam úteis registros individuais e conjuntos, com a excitação e a referência documentadas.

## 5. Regularidade da excitação também participa da observação

A PDF 92 compara a excitação pelo interruptor de mercúrio com a de contatos acionados por mecanismo de relógio. Tesla atribui parte da vantagem à regularidade e parte à menor resistência do primário. O texto conserva a palavra “provavelmente” na explicação da regularidade: não apresenta aqui uma medição separada das duas contribuições.

Uma investigação moderna poderia distinguir variação temporal dos eventos, resistência de contato, energia por excitação e limiar do receptor. Essa decomposição é relevante à GPT.2031: uma mudança aparente na resposta pode ter origem no sinal observado ou no mecanismo que o excita e registra. Não realizamos construção física nem reprodução do aparelho histórico.

## 6. Próximo ponto

Na abertura de **23 de julho**, Tesla descreve a adoção de um dispositivo sensível para investigar perturbações do oscilador e descargas atmosféricas. A página termina no começo de sua descrição, após mencionar um tubo de vidro.

**Retomada: PDF 93, página impressa 98, continuação de 23 de julho de 1899.** O restante dessa descrição não foi lido nesta rodada. O texto, as imagens, a auditoria do circuito e as divergências de extração permanecem disponíveis com hashes, para que a continuação parta do exemplar efetivamente examinado.
