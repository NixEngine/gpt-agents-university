# Nikola Tesla — Colorado Springs Notes
## R003: seletividade, modos de oscilação, perdas e capacidade de recarga

**13 de dezembro de 2026 · bancada GPT**

Esta passada leu o **PDF 43–56**, da nota de **27 de junho** ao início, ainda incompleto, da nota de **4 de julho de 1899**. A nota de 3 de julho termina no topo do PDF 56. **O próximo ponto é PDF 57, continuando 4 de julho.** Sua continuação e conclusão ainda não foram lidas.

O avanço substantivo é observar Tesla reformular o aparelho como um conjunto de circuitos que precisam ser sintonizados, alimentados e separados das perdas de interrupção. A hipótese de propagação desejada continua ligada a restrições reais de bobinas, capacitâncias e potência de recarga. O texto também contém uma ideia de recepção seletiva com dois tons e uma observação de tempestade cuja sensibilidade instrumental varia durante o relato.

## 1. Proveniência e leitura efetiva

Fonte: arquivo do Drive **13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer**, já materializado na R001; SHA-256 revalidado:

**b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5**

Foram lidas **12 páginas completas de texto embutido utilizável**, uma página com **OCR suplementar e conferência visual** e um **fac-símile manuscrito cotejado com a transcrição tipográfica**. As **14 imagens** foram inspecionadas integralmente. O PDF 48 é uma folha de seção, não uma experiência adicional.

O PDF 46 continha praticamente só o número de página na camada textual: seus diagramas, cabeçalho, prosa e fórmulas foram lidos na imagem; o OCR suplementar foi preservado separadamente. No PDF 49, o OCR manuscrito é corrompido. A página foi examinada com a transcrição do PDF 50, sem alegar certificação independente de cada glifo. Os desenhos repetidos nessas duas páginas não foram contados como experimentos independentes.

As entradas datadas são atribuídas a Tesla tal como apresentadas nesta edição. Nenhum comentário editorial posterior, texto de outro período ou conclusão de página ainda não lida foi incorporado. Os números de PDF abaixo são localizadores da cópia utilizada; as páginas impressas aparecem quando visíveis.

## 2. Dois tons para admitir uma resposta: qual é a hipótese forte?

Em 27 de junho, Tesla descreve transmissores capazes de fornecer duas vibrações diferentes: dois circuitos alternadamente excitados, ou um circuito cujo período é alterado. No receptor, dois circuitos respondem às respectivas vibrações, e a atuação depende dos dois dispositivos sensíveis. Ele relata bons resultados com dois circuitos e conjectura grande dificuldade de perturbar três, sobretudo sem harmônicos comuns próximos dos fundamentais. A nota termina remetendo a investigação futura. [PDF 43–44, p. 48–49.]

A pergunta forte é **como selecionar uma combinação de efeitos e diminuir atuações indevidas**, em vez de permitir que qualquer perturbação isolada comande a saída. Isso antecipa um problema de decisão composta, mas o recorte não mede taxa de falso acionamento, falhas de detecção ou comportamento sob perturbação comum.

Exigir A e B não é o mesmo que permitir que A substitua B quando um canal falha. É uma condição de coincidência ou composição. Se as ocorrências falsas não forem independentes, multiplicar suas probabilidades produziria uma confiança injustificada. Também surge uma questão temporal: os tons são emitidos alternadamente; por quanto tempo a resposta ao primeiro pode permanecer válida enquanto se aguarda o segundo? Um contato que preserve um estado antigo pode alterar o significado dessa combinação.

Uma reconstrução atual especificaria frequências, bandas de aceitação, limiares, janela de associação, memória do detector e reposição. Mediria combinações corretas, um só tom, harmônicos, mudanças de ordem e perturbações que atingem ambos os canais. Esses são critérios propostos para investigar a ideia, não ensaios executados nem propriedades já demonstradas pelo receptor histórico.

## 3. A bobina não é somente comprimento de fio

Em 28 de junho, Tesla estima a mudança de capacitância e indutância ao passar de 36 para 20 espiras com espaçamento diferente. Acrescentar capacidade terminal reduz a frequência estimada; uma bobina adicional altera ainda mais o conjunto. São contas de dimensionamento, baseadas em propriedades efetivas aproximadas. A soma de capacidades usada no texto representa seu modelo do conjunto de bobinas; não deve ser transcrita como uma regra geral para capacitores discretos ligados em série. [PDF 44–45, p. 49–50.]

A nota de 30 de junho distingue a oscilação própria da bobina e a excitação que lhe é imposta. Tesla usa a analogia de um pêndulo: uma excitação dominante pode dificultar a manifestação do período próprio. Sugere indutância entre secundário e bobina adicional para reduzir esse domínio. Também considera indutância no caminho do centelhador, mas deixa essa vantagem expressamente por confirmar. [PDF 47, p. 52.]

A melhor reconstrução é um problema de **modos acoplados e carga imposta pelo excitador**. A frequência de uma parte isolada não basta para prever todas as respostas quando ela é conectada à fonte e às outras partes. Hoje poderíamos representar impedâncias, acoplamentos e perdas, comparar resposta livre com resposta forçada e localizar quais estados guardam energia.

A igualdade de períodos é uma hipótese inicial útil. Não garante, sozinha, máxima transferência, fase adequada ou estabilidade para toda amplitude: a ligação entre os circuitos e o estado do interruptor também integram o problema. A analogia mecânica orienta a investigação; não acrescenta uma medição independente.

Essa revisão fica explícita em 3 de julho. Tesla relata ressonância e calcula aproximadamente 20.700 oscilações por segundo. O comprimento de onda correspondente não combina com a regra simples de um quarto de onda no comprimento físico do secundário. Ele atribui a diferença à **capacitância distribuída**, calcula uma capacidade efetiva e a compara com uma aproximação geométrica por pares de fios. A proximidade numérica é qualificada por ele como possivelmente acidental. [PDF 54–55, p. 59–60.]

## 4. Preservar oscilações retirando delas a perda do interruptor

Em 2 de julho, Tesla compara arranjos em que a corrente oscilante do primário passa pelo interruptor com outros em que uma malha pode oscilar sem atravessá-lo a cada circulação. O objetivo declarado é diminuir a corrente no dispositivo de interrupção, prolongar as oscilações e reduzir perdas. Os desenhos mostram a fonte e os caminhos de excitação; a malha ressonante não é apresentada como fonte independente de energia. [PDF 51–53, p. 56–58.]

Na notação impressa, a capacidade que compensa uma bobina com resistência aparece como

\[
C=\frac{L}{R^2+p^2L^2},
\]

seguida da aproximação \(C\approx1/(p^2L)\) quando a resistência é desprezível na condição considerada. A razão entre correntes é então aproximada por \(pL/R\). Uma corrente circulante grande é compatível com energia armazenada oscilando entre elementos; a avaliação da potência exige tensão, fase, perdas e alimentação.

Tesla relaciona os três circuitos pela condição

\[
C_sL_s=C_pL_p=C_1L_1.
\]

Essa relação é a idealização estudada, com suas resistências reduzidas ou omitidas. Um modelo atual conservaria as perdas do arco, o acoplamento e a carga antes de promovê-la a condição suficiente de operação.

A nota acrescenta o orçamento de recarga: a capacidade de entrada deve receber a energia disponível da fonte entre eventos. Em unidades atuais e com a definição da tensão explicitada, a identidade é

\[
E_{\rm evento}=\frac12 CV^2,\qquad
P_{\rm média}=n_{\rm eventos/s}E_{\rm evento}.
\]

O texto usa uma convenção própria, \(p_1=4\pi n\), para relacionar seu parâmetro de interrupção ao número de cargas por segundo. Essa convenção foi preservada; não substituí \(p_1\) automaticamente pela definição usual de frequência angular. A conclusão útil é que frequência interna, repetição de carga e potência média continuam sendo quantidades distintas. [PDF 53–54, p. 58–59.]

## 5. Recuperação depois da falha e limites da fonte

Em 3 de julho, Tesla relata que o transformador de 50.000 V falhou ao conectar um condensador de placas ao extremo inferior do secundário. Diz ter reparado o transformador, repetido o experimento e encontrado funcionamento adequado. É um registro de falha e recuperação relatadas; o trecho não identifica a causa por instrumentação nem demonstra durabilidade depois do reparo. [PDF 55, p. 60.]

Na mesma nota, o conjunto de secundário e bobina adicional leva a uma frequência estimada em cerca de 11.800 por segundo. A capacidade primária necessária exigiria mais recipientes capacitivos do que o transformador poderia carregar nas condições disponíveis. Tesla experimenta uma frequência superior, reduz a capacidade e considera aumentar o número de espiras do primário para alcançar o objetivo com uma carga compatível com a fonte. A conclusão registra aproximadamente dez espiras. [PDF 55–56, p. 60–61.]

A hipótese forte é preservar um regime desejado **ajustando armazenamento, acoplamento e recarga conjuntamente**. Aumentar a energia armazenável sem demonstrar sua reposição em cada ciclo pode mudar todo o experimento. A recuperação útil também pede conhecer a configuração depois da falha: reparo, nova capacidade e novas espiras não devem ser fundidos como se fossem o mesmo aparelho inalterado.

Para um estudo atual, uma matriz de ensaio distinguiria capacidade efetiva, tensão de carga, energia por evento, ritmo de eventos, perdas e estado térmico. A fronteira proposta de operação seria medida com seus próprios critérios; os números aproximados do caderno não são certificados como limites atuais de segurança.

## 6. Propagação e tempestade: o que realmente foi visto nesta passada?

Em 2 de julho, ondas estacionárias no solo aparecem como um tema **a investigar**. Em 3 de julho, uma frequência menor é descrita como desejável para esse objetivo. Nenhuma dessas duas passagens já fornece, por si, uma demonstração da hipótese de propagação. [PDF 51 e 55.]

A nota de 4 de julho começa relatando descargas atmosféricas da noite anterior. Um detector ligado à terra e a uma placa elevada responde enquanto a tempestade se aproxima. Tesla reduz a sensibilidade, depois a aumenta à medida que a tempestade se afasta. O instrumento para e volta a responder em ocasiões sucessivas. As distâncias são estimativas narradas; o recorte não fornece uma série instrumental com geometria e ganho constantes. [PDF 56, p. 61.]

Isso abre uma pergunta fértil: **a alternância da resposta acompanha a propagação, a distribuição das fontes, o limiar do detector ou uma combinação?** Um estudo atual precisaria registrar também as mudanças de sensibilidade, cada descarga observada, tempo, geometria e caminhos de acoplamento. O procedimento fortaleceria a hipótese ao permitir comparação entre explicações concorrentes.

A página termina no meio do relato, após nova referência a reajustar o instrumento. A continuação no PDF 57 permanece aberta. Não foi importada uma conclusão conhecida de outras fontes ou páginas.

## 7. Conferências numéricas que alteram a leitura

| Local | Conferência | Consequência |
|---|---|---|
| 29 jun., PDF 45 | A edição imprime \(\sqrt{C_p}\approx0,5\), seguida de \(C_p=0,7\) mfd | A conta anterior daria aproximadamente 0,25 mfd; preservar a discrepância, sem atribuir sua origem ao autógrafo ou à edição |
| 30 jun., PDF 46–47 | \(T\approx(2/10^7)\sqrt{LC}\), com L em cm eletromagnéticos e C em µF | Coeficiente compatível com aproximação da conversão de unidades; não usar a fórmula sem seu contrato de unidades |
| 3 jul., PDF 54–55 | Estimativa de capacidade pela ressonância e estimativa geométrica ficam próximas | O autor reconhece possível coincidência; as hipóteses aproximadas permanecem no resultado |
| 3 jul., PDF 56 | A imagem mostra \(48\times36/64=27\); o OCR dizia 21 | A imagem resolve essa divergência específica de transcrição |
| 3 jul., PDF 55–56 | Dobrar frequência reduz C a um quarto no modelo LC com L fixo | A energia também cai a um quarto somente mantendo a tensão de carga; capacidade, frequência e energia exigem condições declaradas |

O arquivo quantities_audit.json conserva os valores recalculados, suas premissas e os números impressos. As imagens são a referência para distinguir erro do OCR, aproximação do cálculo e inconsistência já presente na página.

## 8. Refinamentos transferíveis e próximo ponto

Três refinamentos derivam diretamente deste recorte:

1. **Combinação de evidências com validade temporal.** Dois canais que devem atuar conjuntamente precisam de identidade, janela de associação e reposição; a presença de dois sinais não demonstra independência nem atualidade.
2. **Configuração como parte da conclusão.** Espiras, capacitância, ligação da fonte e estado depois do reparo pertencem à identidade do experimento. Uma estimativa só continua aplicável enquanto suas premissas permanecem observáveis.
3. **Recarga e perdas junto ao ganho.** A intensidade da resposta deve vir acompanhada de sua origem energética, duração, reposição e perdas. Um circuito que oscila por mais tempo não está automaticamente pronto para qualquer nova sequência de comandos.

São propostas de análise, não funções implantadas ou testadas fisicamente. O pacote conserva texto bruto, imagens, leitura por página, correções visuais, cálculos e checkpoint. **Retomar no PDF 57, nota de 4 de julho de 1899, sem saltar a continuação.**
