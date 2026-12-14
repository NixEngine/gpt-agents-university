# Caderno Tesla — Colorado Springs — R009

## Recorte e proveniência

Leitura sequencial integral das **PDF 109–116, páginas impressas 114–121**, da edição de **1978** de *Colorado Springs Notes*. O recorte continua a entrada de **30 de julho de 1899** e alcança a de **31 de julho**. Foram lidas **378 linhas de extração**, inspecionadas **oito páginas completas**, quatro imagens em maior resolução e uma ampliação específica do desenho da PDF 111. Não foi lida a página seguinte.

A fonte conserva SHA256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`. Os textos extraídos mantêm seus erros de reconhecimento; números e fórmulas relevantes foram conferidos nas imagens. Não há alegação de acesso ao manuscrito autógrafo. Os dez grupos de recálculos são condicionais: não representam experimento novo nem validação do aparelho histórico.

## 1. Uma descarga visível pode ocultar diferenças de mecanismo

Na continuação de 30 de julho, Tesla descreve faíscas longas, inclusive descargas que alcançavam o solo a partir de uma dobra do condutor. Ao mesmo tempo, o arco entre duas esferas grandes deixava de passar quando elas eram separadas por cerca de um pé. Os fios podiam apresentar luminosidade enquanto a descarga entre as esferas não se estabelecia. Tesla relaciona a diferença à energia disponível, ao raio de curvatura e ao potencial dos componentes. [PDF109]

Essa observação merece reconstrução antes da conclusão. No modelo eletrostático de uma esfera, \(V=kQ/R\) e \(E=V/R\): o mesmo potencial pode coexistir com intensidades de campo diferentes quando a curvatura muda. Portanto, uma diferença de luminosidade ou fuga não identifica sozinha uma diferença de potencial. No aparelho oscilante, diferenças reais de tensão ao longo de condutores também são possíveis; precisariam ser distinguidas das alterações de campo superficial. O exemplo eletrostático é um controle conceitual, não modelo completo da montagem.

Tesla acrescenta um fio fino a uma esfera e relata faíscas de 6,5–7 pés. Apesar da aparência intensa, os para-raios permanecem sem centelhas. Ele muda as conexões entre secundário, bobina adicional e terra; numa das novas configurações as faíscas reaparecem nos para-raios e aumentam com um cabo mais espesso. Interpreta os resultados em termos de oscilações rápidas e harmônicos que diferentes conexões transmitiriam ou atenuariam. [PDF110]

Uma investigação atual poderia distinguir campo superficial, espectro, corrente e tensão, registrando a configuração de cada caminho. O brilho de um ponto do aparelho e a resposta de outro não precisam crescer juntos. O texto fornece uma sequência de intervenções e respostas; não fornece uma medição independente do espectro que selecione unicamente a explicação proposta.

## 2. Frequência, comprimento e parâmetros precisam permanecer ligados

Tesla descreve um sistema com esfera de 30 polegadas e cabo, cuja taxa de vibração atribui a 240.000 por segundo, obtida por método de ressonância. A edição usa a palavra “período” junto de uma quantidade por segundo; nesta análise essa quantidade é tratada como frequência, preservando a terminologia original no texto bruto. Pretende construir uma bobina receptora compatível e usa 186.000 milhas por segundo para calcular comprimento de onda de 0,775 milha. A meia onda corresponde a **2.046 pés**, próxima dos 2.000 pés arredondados no texto. O enrolamento secundário tem 32 camadas de 160 espiras, totalizando 5.120 espiras. Um comprimento médio de 4,795 polegadas por espira produziria essa meia onda; o autor escreve “um pouco mais de 4,5”. [PDF111]

Esse cálculo é uma proposta de dimensionamento. A equivalência entre comprimento do fio, velocidade assumida e modo próprio da bobina exige hipóteses adicionais. O recorte não mede separadamente todas essas relações.

Há uma discrepância aritmética importante na inversão LC. Com 240 kHz e 0,5 µF, resulta \(L=1/[(2\pi f)^2C]\), ou **0,879524 µH**, equivalentes a aproximadamente 879,524 cm históricos de indutância. A expressão impressa \(2/(480\pi)^2\), em henry, dá o mesmo resultado, mas a edição apresenta **9.000 cm**. Mantidos 0,5 µF e 9.000 cm, a frequência seria cerca de 75 kHz, não 240 kHz. [PDF111]

A expressão geométrica impressa para o primário, \((28,3\times2500/9,525)\times1,257\), fornece aproximadamente 9.336,77, próxima dos 9.358 apresentados; essa proximidade não resolve a incompatibilidade anterior. O caderno verifica a aritmética literal sem assumir que o coeficiente ou o modelo geométrico estejam validados. A origem dos desvios — cálculo, unidade, transcrição ou edição — permanece aberta.

**Nota bibliográfica sobre a unidade:** a *NBS Circular 60* (1916), seção 6, “Inductance”, página impressa 45/PDF 47, identifica a unidade eletromagnética cgs como 0,001 microhenry e registra sua denominação histórica “centimeter”. A tabela de conversões NIST SP 811, apêndice B.9, informa 1 abhenry = 10⁻⁹ H. Esses trechos sustentam a conversão usada neste recálculo: 1 cm histórico de indutância = 1 nH. O agente principal abriu e leu os trechos selecionados nesta rodada; não houve leitura integral dessas publicações. A confirmação da unidade não determina a origem da discrepância na edição de Tesla. Fontes: [NBS Circular 60](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular60.pdf) e [NIST SP 811, apêndice B.9](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9).

## 3. O pico inicial e o valor estabilizado são observações diferentes

Na PDF 112, Tesla usa um voltímetro Weston para observar a tensão no primário do transformador sob três configurações de capacitância. A tabela registra:

| Capacitância publicada | Tensão inicial | Tensão estabilizada |
|---|---:|---:|
|0,03424 µF|102 V|122 V|
|0,04336 µF|102 V|126 V|
|0,0498 µF|102 V|130 V|

O autor acrescenta que, ao fechar a chave, a indicação primeiro subia mais e depois se estabilizava nos valores tabulados. **A tabela não registra os máximos transitórios.** Também não fornece a duração desses transientes ou a resposta temporal do instrumento. As elevações estabilizadas são aproximadamente 19,61%, 23,53% e 27,45% em relação a 102 V. Não substituí o pico desconhecido pelo maior valor da tabela.

Essa distinção se conecta diretamente aos estudos temporais: uma observação resumida por valor estabilizado responde a uma pergunta diferente de um registro de pico ou trajetória. Preservar que houve um transiente, mesmo sem quantificá-lo, evita transformar a ausência de amostras detalhadas em ausência do fenômeno.

## 4. Tesla encontra a falha de um indicador indireto

Em 31 de julho, Tesla compara frascos chamados “Maniton” ou “Mantion” na edição com jarros antigos. Corrige as deflexões pela quantidade de frascos e pela diferença de tensão: sete novos têm deflexão média 20,66 a 164 V; dois antigos, 19,7 a 167 V. A normalização descrita fornece razão de capacitâncias por unidade de aproximadamente **0,3051**, arredondada a 0,3. Com 39 unidades novas contra 16 antigas por tanque, a razão arredondada das capacidades seria 0,73125. [PDF113]

O episódio mais instrutivo aparece na página seguinte. Tesla tenta estimar espessura a partir de peso e área. A relação de massas 24/32, corrigida pela relação de superfícies, produz espessura relativa de aproximadamente **1,291**, próxima de 1,3. Porém, ao quebrar vários frascos, encontra espessura aproximadamente **três vezes** maior nos novos. Identifica que a distribuição desigual do vidro, particularmente o fundo pesado dos antigos, prejudica a inferência pelo peso. [PDF114]

O próprio texto conserva observação indireta, confronto e revisão. O peso não se tornou inútil; mostrou-se insuficiente para representar a propriedade relevante com aquela regra. A inferência também dependeria de densidade comparável e de espessura suficientemente uniforme. O recorte não fornece distribuição completa dessas grandezas.

Tesla destaca ainda a espessura do ponto mais fraco, porque é ali que o frasco rompe. O critério muda: uma média pode servir para estimar quantidade de material, enquanto uma região vulnerável pode dominar um modo de falha. Essa diferença oferece uma ponte concreta com a declaração prévia da função de perda e da propriedade que o observador deseja estimar.

## 5. Escolher uma alternativa exige preservar o objetivo

Com a razão de capacitâncias arredondada, as superfícies aproximadas e espessura relativa 3, Tesla estima capacidade indutiva específica do vidro novo aproximadamente 55% maior. O recálculo dá 1,5494 sob essas hipóteses. A geometria é simplificada e a espessura não uniforme; o resultado permanece uma inferência condicional. Trata-se de outra comparação de frascos, não de substituição silenciosa da estimativa 44,4% discutida na R008. [PDF114]

Na comparação com frascos Vichy, a espessura maior pode ser atraente mecanicamente, mas reduz a capacitância disponível para a configuração de dois conjuntos em série que ele pretende usar. A mesma alternativa recebe avaliações diferentes conforme a conexão e a função desejadas. O relato não fornece valores de todas as alternativas sob todos os estados, por isso não calculei um arrependimento retrospectivo formal.

Os testes históricos de ruptura também merecem conservar seu contexto. Foram usados sete frascos de parede relativamente fraca; três romperam após algum tempo na condição mais elevada relatada, a 22.500 V, em teste a **144 ciclos por segundo**. Tesla observa que a ruptura de um frasco podia ser seguida por outras e mantém duas explicações candidatas: oscilações elétricas ou concussão mecânica. A duração completa e a ordem dos eventos não são fornecidas. [PDF115]

Consequentemente, 3/7 não foi convertido em probabilidade de falha independente, e a inferência histórica sobre dois conjuntos suportarem 30.000 V não foi adotada como classificação de segurança reproduzida. O teste a 144 Hz também não qualifica automaticamente uma aplicação oscilatória a 240 kHz.

## 6. Movimento interno e efeito útil no circuito externo

Nas PDF115–116, Tesla passa à capacidade distribuída entre espiras. Explica que parte da carga oscila localmente e não contribui do mesmo modo para o movimento que deseja produzir entre terra e terminal externo. Propõe segmentar o secundário e inserir condensadores, discutindo também geometria e espaçamento das espiras.

O texto chama parte desse movimento de perda “para o propósito” do aparelho. Isso deve permanecer ligado ao objetivo: energia armazenada reativamente não é, só por isso, energia dissipada irreversivelmente. Para comparar projetos seria necessário distinguir armazenamento, dissipação, transferência externa e condições de excitação.

A entrada termina nesta passada quando Tesla começa a considerar situações em que o que parecia inconveniente — espiras próximas do terminal — poderia ser aproveitado. A continuação não foi antecipada.

## Índice de pesquisa proposto por Júnior

**“Prepare-se antes. Aja durante. Reflita depois.”** A formulação é de Júnior, não de Tesla. Neste recorte ela ajuda a organizar expectativas e condições antes do ensaio, intervenções descritas durante sua execução e comparações/revisões depois. As datas diárias da edição não autenticam a sequência de escrita de cada hipótese; por isso o ledger preserva a narrativa sem inventar instantes ausentes. Uma revisão posterior pode alterar a explicação sem apagar a expectativa que motivou a tentativa.

**Retomada exata:** PDF 117, página impressa 122, continuação da discussão de capacidade distribuída sob a entrada de 31 de julho de 1899. As observações históricas, propostas do autor, contas condicionais e sugestões atuais estão separadas no ledger acompanhante.
