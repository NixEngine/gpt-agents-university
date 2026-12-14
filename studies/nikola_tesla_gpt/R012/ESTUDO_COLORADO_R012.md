# Tesla — Colorado Springs Notes — leitura R012

## Cobertura e referência

Esta passada cobre **oito páginas: PDF 133–140, impressas 138–145**, de Nikola Tesla, *Colorado Springs Notes 1899–1900*, edição de 1978. Todas tiveram extração completa e inspeção visual individual em renderização de 1600 px. São páginas de corpo tipográfico com circuitos, números e uma expressão de período; não são oito páginas de manuscrito. A fonte é a mesma de R011, com SHA-256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`, conferido novamente antes da leitura. As referências S1 abaixo apontam a essa edição e à paginação indicada.

O recorte termina a entrada de 3 de agosto, acompanha as entradas de 5 a 10 de agosto e inicia a de 11 de agosto de 1899. A numeração dos diagramas reinicia entre entradas; ela precisa ser vinculada à data para evitar confusão. O original, os extratos e as imagens permanecem no conjunto privado. Este texto e seus recálculos são elaboração própria.

## 1. Diagramas pendentes: excitação preparatória e ajustes

O início de PDF 133 completa os diagramas 4 e 5 da entrada de 3 de agosto, vistos em R011. No primeiro, o elemento sensível pode ser um intervalo muito pequeno entre duas pontas, em meio cuja capacidade de isolamento já está reduzida; uma indutância ajustável estabelece uma derivação que permite corrente pequena e carga preparatória. No segundo, uma bobina de indução adicional, sua bateria e seu interruptor produzem a excitação preparatória. O texto admite mais de uma posição para o relé. Não fornece nesta passagem valor de distância entre pontas, curva de ruptura ou dispersão do limiar. [S1, PDF 133 / impressa 138]

As modificações de 5 de agosto incluem derivação resistiva ou indutiva do elemento sensível, ajuste da ação da bateria, um segundo elemento sensível e arranjos em que esse segundo elemento é omitido. A fonte explica que alguns acessórios foram deixados fora dos desenhos para clareza. Portanto, a ausência gráfica de uma resistência ajustável não demonstra sua ausência na montagem. Os desenhos não são listas completas de materiais. [S1, PDF 133–134 / impressas 138–139]

## 2. Interferência do próprio aparelho e melhoria qualitativa

Na entrada de 6 de agosto, a fonte descreve um dispositivo com tubo de vidro giratório, tampões metálicos e fragmentos de níquel, além de mudanças de limpeza e disposição elétrica. Para uma das montagens informa distância entre tampões de 1/8 de polegada, diâmetro de tubo de 1/4 de polegada, enchimento pela metade e condensador anotado como 1/2 mfd. As duas dimensões correspondem a 3,175 mm e 6,35 mm; essas conversões não acrescentam precisão às medidas históricas. [S1, PDF 135 / impressa 140; recálculo R012]

Uma alteração coloca o receptor em série com o dispositivo sensível para reduzir a influência do interruptor sobre ele. Outra teria tornado a atração da alavanca mais regular, permitindo ajuste melhor. Tesla qualifica os resultados de maneira progressivamente favorável e menciona alimentação por uma célula seca. Não fornece traço temporal, força medida, número de ciclos, tensão sob carga ou taxa de erro. O ganho documentado aqui é uma comparação qualitativa relatada pelo experimentador. [S1, PDF 134–135 / impressas 139–140]

A linha isolada na página 140 que menciona ondas estacionárias e tubulação de água foi preservada como anotação, sem convertê-la em demonstração experimental: nessa linha não há método, série de posições, amplitudes ou resultados que sustentem tal conclusão. [S1, PDF 135 / impressa 140]

As entradas de 7 de agosto comparam disposições do secundário e do relé. Uma resistência do dispositivo não excitado de aproximadamente 100.000 Ω ou mais e um relé próximo de 1.000 Ω aparecem em contextos distintos. Esses números não devem ser usados para inferir uma divisão de tensão sem a topologia e o regime correspondentes. A descrição de um secundário praticamente aberto é uma aproximação de funcionamento proposta pela fonte, não afirmação de impedância literalmente infinita em todas as frequências. [S1, PDF 135–136 / impressas 140–141]

O autor também relata resposta a uma campainha distante e conjectura que a excitação por indução poderia conservar maior liberdade dos fragmentos de níquel do que uma conexão direta à bateria. A resposta narrada e essa explicação mecânica têm estatutos diferentes. Não há distância numérica, campo medido, amostra de tentativas ou taxa de disparos sem estímulo. [S1, PDF 136 / impressa 141]

## 3. Retirada da excitação: a continuação que faltava

**A página impressa 142 documenta explicitamente uma dificuldade de restabelecimento.** Quando o ajuste era muito delicado, a rotação por vezes não retirava a excitação com a rapidez considerada necessária. Tesla relata que interromper o circuito da bateria retirava a excitação nos ensaios descritos. Em consequência, o relé passou a abrir um contato desse circuito. O arranjo permitia acionar um aparelho associado por outro contato; depois, o texto descreve substituição desse contato por um circuito de alta resistência com outro relé. [S1, PDF 137 / impressa 142]

Isso acrescenta à leitura R011 uma ação de retirada de excitação e uma razão para escolhê-la. Entretanto, não quantifica tempo de recuperação, resistência final, repetibilidade ou taxa de sucesso. A linguagem ampla do relato não estabelece garantia universal. Também não prova que todos os estados internos voltavam ao mesmo valor antes da próxima perturbação.

Na mesma página, a interferência do interruptor no relé volta a ser registrada. A fonte descreve um ramo próprio com resistência ou indutância ajustada, seguido de variantes de interrupção magnética e de excitação auxiliar. Preparação, resposta, ação do relé e retirada de excitação são etapas distinguíveis no texto. [S1, PDF 137–138 / impressas 142–143]

**Inferência metodológica para GAU/BVG:** o registro do evento de saída deve incluir a procedência da perturbação, a condição preparatória, a possível interferência produzida pelo aparelho e a verificação de recuperação. Um acionamento posterior ao evento não demonstra sozinho que o evento foi sua causa. Um comando de recuperação emitido não equivale a um estado inicial medido novamente. Essas são propostas atuais de registro, não campos que a fonte histórica tenha documentado quantitativamente.

## 4. Ajustes, sincronização e resultados desfavoráveis

As variantes de 8 e 9 de agosto usam baterias auxiliares, indutâncias e bobinas com ajustes para preparar a excitação. Duas disposições são julgadas inferiores a anteriores; o autor passa então a um interruptor de dois contatos que abre e fecha os dois primários conjuntamente. A simultaneidade é a operação declarada do arranjo, sem diferença de tempo medida entre contatos. O texto não permite atribuir tolerância temporal ou frequência de operação. [S1, PDF 138–139 / impressas 143–144]

Em 10 de agosto, novas variantes procuram evitar dificuldades como o fechamento permanente do caminho do condensador. Os arranjos recebem avaliações distintas: um razoavelmente favorável, outro pouco favorável e outro intermediário. Esses resultados foram mantidos no estudo junto às melhorias. A alteração final busca carregar um condensador sob maior força eletromotriz mantendo pequena a corrente pelo dispositivo sensível. Não há números que definam essas duas grandezas nesta página. [S1, PDF 139–140 / impressas 144–145]

O conjunto mostra adaptação experimental de topologia, preparação e acoplamento. Não demonstra estabilidade formal de um sistema de controle: faltam resposta perturbacional quantitativa, condições iniciais completas e séries de repetição.

## 5. As 576 garrafas: comparação com padrão e arredondamentos

A entrada de 11 de agosto inicia uma medição de capacidade das novas garrafas. Três tanques utilizavam vidro verde e os demais vidro escuro. A fonte relata pequena diferença entre os tipos e capacidades aproximadamente iguais entre tanques após ajuste do enchimento; não apresenta nesta página os resultados individuais de cada tanque. As 576 garrafas, ligadas em paralelo conforme o contexto da conta, foram comparadas com um padrão de 1/2 mfd. As deflexões aproximadas foram 36° para o padrão e 44° para as garrafas. [S1, PDF 140 / impressa 145]

**Reprodução da razão usada pela própria fonte:** 0,5 × 44/36 = 11/18 ≈ 0,611111 mfd. Isso verifica a aritmética da comparação, sem estabelecer a calibração, a linearidade do instrumento ou uma incerteza de medição. Os valores exatos abaixo são exatos apenas em relação aos números tomados como entrada; não tornam exata a experiência histórica.

| Grandeza | Sem arredondar etapas, a partir de 11/18 | Valor decimal apresentado na fonte |
|---|---:|---:|
| Conjunto das 576 garrafas | 0,611111… mfd | 0,611 mfd |
| Média por garrafa | 0,00106095679… mfd | 0,00106 mfd |
| Tanque com 36 garrafas | 0,038194444… mfd | 0,03816 mfd |
| Lado com oito tanques | 0,305555556… mfd | 0,30528 mfd |
| Dois lados iguais em série | 0,152777778… mfd | 0,15275 mfd |

O agrupamento confere: 576/36 = 16 tanques, oito de cada lado. Mas a conta impressa percorre mais de um caminho de arredondamento. O valor por tanque usa a média por garrafa já arredondada; o valor final em série retorna ao total 0,611 e o divide por quatro. Por isso, 0,30528/2 = **0,15264**, diferente de **0,15275**. A diferença de 0,00011 mfd foi preservada, sem escolher um novo valor medido. [S1, PDF 140 / impressa 145; recálculo R012]

A conversão histórica usada na própria página multiplica a capacidade em mfd por 9×10⁵ para expressá-la em centímetros. Com o valor arredondado 0,00106, o produto é **954 cm**, enquanto a página registra **955 cm**. O valor não arredondado por garrafa produziria 954,861… cm, que arredonda para 955 cm. Assim, os números são compatíveis com caminhos de arredondamento diferentes, mas a igualdade impressa não fecha literalmente com todos os algarismos exibidos. Não se pode afirmar qual precisão intermediária foi usada pelo autor. [S1, PDF 140 / impressa 145; recálculo R012]

Essa divergência se propaga: 0,03816×900.000 = 34.344 cm, enquanto 36×955 = 34.380 cm; 0,30528×900.000 = 274.752 cm, enquanto oito vezes 34.380 = 275.040 cm. A conversão do valor final 0,15275 produz corretamente 137.475 cm. Nenhuma dessas diferenças autoriza estimar por si só erro experimental das garrafas.

## 6. A equação que o extrato não recuperou

A inspeção visual do rodapé de PDF 140 recuperou uma expressão que não aparece no extrato automático: para uma espira primária, L = 7/10⁵ H; a página apresenta período próximo de 2,054/10⁵ s e frequência de 48.700 por segundo. A expressão equivale a:

\[
T=2\pi\sqrt{LC},\qquad L=7\times10^{-5}\ \mathrm H,
\qquad C=0{,}15275\times10^{-6}\ \mathrm F.
\]

Para reproduzir a conta de período, interpreta-se a notação histórica mfd como microfarad, coerente com o fator 10⁻³ na expressão de período impressa. Com esses valores, o recálculo resulta em **T ≈ 20,54563 μs** e **f ≈ 48.672,15 Hz**. A frequência anotada é compatível com arredondamento a três algarismos significativos. O período impresso não é idêntico ao valor recalculado; sua diferença absoluta é cerca de 0,00563 μs. [S1, PDF 140 / impressa 145; recálculo R012]

Esse resultado é o período de um modelo ideal a partir de parâmetros fornecidos. Não é uma medição de frequência nesta página, nem tempo de detecção, de funcionamento do relé, de recuperação ou de atraso da informação. Esta distinção é central para a continuidade da bancada: uma escala temporal calculada para um componente não pode substituir a escala temporal de outra etapa do aparelho.

## Retomada

**Próxima leitura: PDF 141 / impressa 146.** Apenas o início e a paginação da próxima página foram consultados para orientar a retomada; ela não integra as oito páginas declaradas como lidas. A abertura prossegue com modificações de aparelhos de sinalização e excitação inicial. Não foi identificado novo cabeçalho de data nesse trecho inicial; retomar no contexto da entrada de 11 de agosto até verificar a continuação completa.

A próxima passagem deverá acompanhar as novas disposições sem converter avaliações qualitativas em dados quantitativos. Os dois pontos numéricos abertos de R011 permanecem preservados. Nenhuma revisão da leitura parcial do manuscrito de R010 foi feita.
