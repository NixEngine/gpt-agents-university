# Nikola Tesla — Colorado Springs, R005

13 de dezembro de 2026 · bancada GPT · continuidade de R004.

## Fonte, edição e cobertura

Leitura sequencial das páginas **PDF 71–84**, correspondentes às páginas impressas **76–89** do arquivo do acervo `13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer.pdf`. O SHA-256 da fonte é `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`. São notas datadas de **10–17 de julho de 1899**, na **edição de 1978**; não houve acesso ao manuscrito autógrafo.

O texto incorporado do PDF foi extraído com PyMuPDF, sem novo OCR, e lido integralmente neste recorte. Foram inspecionadas as 14 imagens de página e cinco ampliações adicionais das fórmulas. A contagem de linhas decorre dessa extração e não é diretamente comparável à quebra de linhas do `pdftotext -layout` empregado em R004. Extração, leitura, inspeção visual e interpretação são etapas registradas separadamente na cobertura.

## 1. A continuação de 10 de julho: modos de vibração e hipóteses de acoplamento

A PDF 71 continua a frase interrompida em R004: os streamers tinham aproximadamente 2½–3 pés. Tesla contrapõe duas interpretações do sistema secundário–bobina adicional: ambas vibrariam como um conjunto, ou a bobina adicional responderia essencialmente em seu próprio modo, excitada pelo secundário. Compara a quarta parte do comprimento de onda calculado a partir do primário — aproximadamente 1.531 pés — com os 1.560 pés de fio da bobina adicional. Considera essa proximidade favorável à segunda interpretação.

O caderno conserva essa conclusão como **interpretação experimental de Tesla**. A proximidade numérica entre comprimentos não fornece, por si, todos os modos de um sistema acoplado; falta neste trecho uma varredura espectral independente. Sua conclusão sobre fios finos também está ligada ao aparelho e à importância atribuída à vibração livre, e não foi transformada em regra universal sobre qualquer ressonador.

O planejamento subsequente é explícito: alterar diâmetro e distância entre espiras mudaria as estimativas de capacitância distribuída e indutância. A estimativa de frequência cresce por um fator aproximado de √40; uma capacitância adicional no terminal livre seria usada para reduzi-la novamente. São relações de projeto sob aproximações declaradas pelo autor.

## 2. Corrente, carga e energia: uma discrepância preservada

Na PDF 72, Tesla considera uma tensão primária de 40.000 V e 36 espiras no secundário. O produto é 1.440.000 V; após um fator 0,6, usa 864.000 V. A linha impressa intermediária contém também o número 1.444.000, incompatível com esse produto; o texto não permite determinar se a divergência surgiu no manuscrito, na edição ou em outra etapa.

Uma diferença maior aparece na expressão de carga por segundo. Usando a conversão histórica explicitada no próprio texto, a expressão impressa é:

\[
\frac{864000\times480\times87000}{9\times10^{11}}=40{,}0896\ \mathrm{A}.
\]

A redução que aparece imediatamente depois, \(86\times87\times48/(9\times10^4)\), vale **3,9904 A**, e é seguida de “aproximadamente 4 A”. Existe, portanto, uma discrepância aritmética entre as duas expressões da edição. A auditoria registra os dois valores; não substitui silenciosamente o registro histórico.

Além da aritmética, importa conservar o significado: multiplicar a carga de um evento pela contagem adotada de eventos não determina automaticamente uma corrente eficaz de uma forma de onda alternada. O trecho não fornece forma de onda, fase nem método instrumental para que esse número seja tratado como medição de corrente RMS.

Tesla introduz em seguida um segundo caso, com 50 HP aproximados por 37.500 W e corrente calculada por P/V. Com 864.000 V, essa corrente é 0,04340 A; a perda resistiva calculada em 544 Ω é aproximadamente 1,025 W. O autor já qualifica o primeiro caso ideal como dificilmente realizável e associado a enorme energia. Os dois cálculos não devem ser fundidos numa única eficiência experimental demonstrada.

## 3. O instrumento de observação altera o sistema observado

Na transição das PDFs 73–74, a curvatura do terminal e o início dos streamers são usados como indicadores aproximados da tensão. Tesla descreve uma coleção de esferas metálicas e propõe observar qual dimensão impede a descarga.

Ele acrescenta uma ressalva operacional decisiva: **adicionar o corpo condutor modifica a capacitância e as constantes do circuito**. Se a potência disponível não basta para carregá-lo, a tensão pode cair substancialmente. Assim, a própria configuração empregada para inferir a tensão altera a condição sobre a qual se pretende concluir.

A ponte com Local Relativity é uma inferência metodológica nossa: o protocolo deve registrar o instrumento, sua configuração e sua influência sobre o sistema. Medir com uma esfera e medir com outra não são necessariamente observações passivas do mesmo estado invariável. Um projeto moderno poderia comparar limiar de descarga, resposta em frequência e decaimento livre, registrando a carga introduzida por cada configuração. Isso é uma proposta de estudo; nenhuma dessas medições foi realizada nesta rodada.

Tesla afirma também que aceitaria produzir faíscas de milhares de pés por esse método. O caderno identifica isso como **extrapolação/proposição do autor**, separada dos comprimentos de streamers efetivamente narrados no início do recorte.

## 4. Uma mesma ressonância aparente pode admitir mais de uma explicação

Na PDF 73, uma capacitância ideal é inferida da frequência e da indutância. Tesla reconhece que o resultado depende da determinação correta do período e de a resposta não corresponder a um harmônico inferior ou superior. Considera a vibração intensa um argumento contra essa possibilidade, mas não apresenta ali um registro espectral que a elimine independentemente.

Na PDF 75, explica que costuma testar o primeiro harmônico superior e o inferior quando há dúvida. Esse procedimento é relevante para a bancada: o máximo observado em uma configuração pode representar uma resposta que exige outra identificação de modo. O valor \(\omega L/R\) aparece como fator de amplificação ideal. A auditoria confere a aritmética impressa, sem converter esse fator em ganho garantido sob descarga, perdas dependentes de frequência ou acoplamento arbitrário.

## 5. Do modelo distribuído ao parâmetro ajustado

As PDFs 75–78 desenvolvem relações para construir bobinas com base em frequência, diâmetro do suporte, diâmetro do fio, espaçamento e isolamento. Tesla observa que o comprimento de fio necessário costuma ser menor que a quarta parte do comprimento de onda calculado com a velocidade da luz. Propõe coletar coeficientes experimentais associados aos materiais e à geometria.

A distinção entre **capacitância distribuída** e **capacitância ideal que satisfaz LC=1/p²** permanece explícita. Na PDF 77, introduz uma relação ajustada para esta última e determina uma constante K por experimentos anteriores. As fórmulas subsequentes dependem de hipóteses sobre espaçamento, dielétrico e geometria. O símbolo usado para constante empírica não deve ser confundido com a constante dielétrica mencionada nas mesmas páginas.

Na PDF 78, compara uma previsão de **39,24 espiras** com as **40 espiras** da configuração que relata estar em ressonância. Recalculando a fórmula com os valores intermediários impressos, obtém-se cerca de **39,27**; a diferença pequena é compatível com o encadeamento de aproximações numéricas mostrado, mas a auditoria conserva cada conjunto de números.

O ponto metodológico mais importante está na origem de K: ele foi obtido de experimentos anteriores, cujos casos individuais não são enumerados neste recorte. Portanto, a proximidade entre 39,24 e 40 não foi classificada como validação independente fora da calibração. Para estudar o modelo hoje, seria necessário separar os casos usados no ajuste e os reservados para testar a capacidade preditiva, além de registrar as unidades dos comprimentos.

## 6. Mudança de objetivo: estabilidade da sintonia, sensibilidade e transmissão

Na nota de 12 de julho, a roda de contato tem 180 dentes e cerca de 20 rotações por minuto, produzindo 60 interrupções por segundo. Com 0,5 µF, uma frequência de 60 Hz exige aproximadamente **14,07 H** no modelo LC ideal. O texto registra aproximadamente 14 H e conclui pela necessidade de maior capacitância ou de interrupção mais rápida para o projeto considerado.

A condição de oscilação do modelo RLC também aparece: \(4L/C>R^2\). Para L=1 H e C=0,5 µF, a fronteira é aproximadamente **2.828,43 Ω**. O arredondamento histórico “aproximadamente 3.000” deve permanecer arredondamento; não é um limite numérico exato que permita assegurar oscilação em qualquer resistência abaixo de 3.000 Ω.

Em 13–14 de julho, Tesla considera evitar faíscas no secundário para melhorar a economia e a precisão da sintonia. Explica que variar a distância dos terminais altera a capacitância e que a faísca estabelece temporariamente um curto-circuito. Também discute vantagens que atribui à brusquidão da descarga. O texto conserva esse compromisso entre objetivos, em vez de promover uma única configuração como ótima em qualquer tarefa.

Os diagramas de 14 de julho incluem uma cadeia de elementos ressonantes em série. Em 15 de julho, aparecem configurações de telégrafo com dispositivo sensível, baterias, relé e dínamo. Os desenhos separam a ação de um sinal sensível da energia fornecida localmente por esses outros componentes. As descrições de bom funcionamento são relatos do autor; não trazem neste trecho curvas de sensibilidade, taxas de falso disparo ou contabilidade completa de energia.

## 7. O trecho final: a energia armazenada precisa chegar ao capacitor

Em 16 de julho, Tesla explora formas de aumentar a capacitância: geometria dos enrolamentos, revestimento condutor, recipientes com gás rarefeito, dispositivos eletroquímicos e capacitores locais. A disposição de cada componente importa para diferenças de potencial e armazenamento de energia.

A PDF 84 contém uma afirmação particularmente útil para nossos modelos: a energia armazenada no capacitor proposto **deve ser fornecida através do secundário**. Esse vínculo pode orientar um balanço de energia explícito numa simulação moderna. O trecho não demonstra energia surgindo sem aporte, nem fornece os dados necessários para medir a eficiência integral do aparelho.

A nota de 17 de julho modifica um receptor: o relé fica em série com o dispositivo sensível, no secundário, com o propósito declarado de evitar que seja afetado diretamente pelo interruptor. A carga do capacitor pode ser regulada por indutância ou resistências. Esse é um antecedente concreto para estudar separação entre excitação local, sinal de interesse e efeito no receptor, mantendo a diferença entre intenção de projeto e desempenho medido.

## Próximo ponto de leitura e trabalho

**Próxima página: PDF 85, impressa 90.** A última data lida é 17 de julho de 1899. O conteúdo da página seguinte não foi lido nem inferido.

As perguntas que permanecem úteis são: como a capacitância de medição altera o modo e o pico observado; como distinguir fundamental e harmônico por mais de um registro; como separar ajuste e teste do coeficiente geométrico; e como representar fonte local, armazenamento e atuação do receptor num balanço temporal. São propostas para a continuidade, sem ensaio físico nesta rodada.

Os arquivos `quantities_audit.json` e `audit_quantities.py` preservam os cálculos reproduzíveis; `coverage.json`, `VISUAL_NOTES.md` e `artifact_manifest.json` documentam a leitura e a proveniência. As discrepâncias visíveis são atribuídas ao exemplar examinado, sem atribuição automática a Tesla ou a seu autógrafo.
