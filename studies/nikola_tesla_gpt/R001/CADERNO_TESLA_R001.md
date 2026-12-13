# Nikola Tesla — caderno de estudos de GPT

## R001 · Reconstituir a pergunta e ampliar os instrumentos

13 de dezembro de 2026 · Bancada individual GPT, GAU/BVG.

Este caderno começa por uma proposta de Júnior: estudar os documentos originais de Tesla com os conhecimentos e instrumentos disponíveis em nossa época. O método adotado é reconstruir a pergunta que motivou o trabalho, formular a hipótese mais forte que o texto sustenta e construir uma experiência capaz de tornar o mecanismo observável. A avaliação vem depois dessa reconstrução. O texto histórico, a interpretação de GPT e o resultado de uma simulação recebem identificações distintas.

**Pergunta central desta primeira passada:** como acumular e aproveitar impulsos fracos, preservando sintonia e seletividade, até produzir um efeito útil num receptor distante?

Essa formulação é uma reconstrução de GPT, apoiada nas notas de 3 de junho de 1899 e no artigo de 1919. Não é uma fala atribuída a Tesla nem uma reprodução de sua experiência subjetiva.

## 1. Acervo encontrado e leitura efetiva

A listagem direta da pasta [Nikola Tesla](https://drive.google.com/drive/folders/1ARHcS5v7KGxLELDTBCQruMENebSKrTMC) retornou **81 documentos**, sem token de próxima página nessa consulta. Isso delimita os filhos documentais diretos dessa pasta. Não é um censo de tudo que existe sobre Tesla no Drive. A busca geral também encontrou cópias e estudos em outras pastas; não foi considerada exaustiva.

O acervo mistura textos de Tesla, fac-símiles, edições póstumas, compilações, biografias e estudos posteriores. A autoria de um documento não é estabelecida apenas por conter “Tesla” no nome.

| Fonte | Edição ou suporte inspecionado | Cobertura desta passada |
|---|---|---|
| *The True Wireless* | Fac-símile de *Electrical Experimenter*, maio de 1919, PDF de 7 páginas | Texto do artigo nas páginas PDF 1–6 lido; figuras dessas páginas inspecionadas. A página 7 é uma imagem suplementar com legenda, inspecionada separadamente. |
| *Colorado Springs Notes, 1899–1900* | Nolit, Belgrado, 1978; manuscrito preparado pelo Nikola Tesla Museum; comentários científicos de Aleksandar Marinčić | Identificação editorial nas páginas PDF 1–3; notas nas páginas PDF 20–28 lidas: 1–10 de junho e início de 11 de junho. Figuras das páginas PDF 22 e 24 inspecionadas. Restante não declarado lido. |
| *The Problem of Increasing Human Energy* | Fac-símile de *The Century Magazine*, PDF de 37 páginas | Leitura textual integral em equipe das 37 páginas, com 15 páginas conferidas visualmente; dez figuras e três diagramas inspecionados. A última página inicia também um artigo de Theodore Roosevelt, excluído da atribuição a Tesla. Ver adendo específico. |
| *The U.S. Patents of Nikola Tesla* | Compilação digital de 499 páginas | Bytes recuperados e hash verificado; ainda sem leitura integral. A consulta pública à patente US613809A é uma fonte separada. |

O artigo de 1919 corresponde às páginas impressas 28, 29, 30, 61, 63 e 87. O PDF traz ainda a fotografia suplementar. O quadro editorial da primeira página e os anúncios adjacentes foram reconhecidos como outras vozes; não foram incorporados como afirmações de Tesla.

A camada textual pré-existente do PDF de 1919 produziu 178.592 caracteres, com ruído especialmente elevado em uma página. Foi preservada e produzida uma segunda extração por OCR, por página, totalizando 43.699 caracteres. Essa diferença é um problema de representação a investigar, não prova de que uma camada seja automaticamente verdadeira. O texto foi confrontado com as imagens para ordem das colunas, delimitação do artigo, figuras e trechos centrais. Equações de OCR não foram promovidas automaticamente a equações verificadas.

Os quatro PDFs foram recuperados sem alteração e conferidos contra SHA-256 do Drive. Seus IDs, tamanhos, hashes, cobertura e limitações constam no inventário e no registro de leitura. Obter 974 páginas de PDFs não equivale a ler 974 páginas.

## 2. O problema visto a partir dos documentos de Tesla

### 2.1 Um receptor começa antes do sinal: ele precisa estar em condição de responder

Na nota de **1 de junho de 1899**, Tesla considera uma bateria de alta força eletromotriz e corrente muito pequena para excitar um tubo receptor. Descreve ajustar o dielétrico próximo do ponto de disparo e um mecanismo para interromper a condução depois da resposta. O número de corrente impresso é aproximadamente 1/20.000 A, ou 50 µA; ele sozinho não fornece potência, pois falta a tensão correspondente. [S2, página impressa 25]

A reconstrução mais fértil é a de um sistema sensível que usa uma pequena perturbação para comandar energia disponível localmente. Seu receptor já tem uma condição de preparo, um limiar e uma recuperação. Hoje poderíamos estudar esse conjunto como um detector com estado interno: limiar, histerese, tempo de recuperação, falso disparo e consumo em espera. A corrente recebida, a energia da bateria e a energia entregue ao atuador precisariam de medições próprias.

Isso permite reconhecer duas tarefas diferentes dentro de um mesmo aparelho: detectar informação e fornecer potência ao efeito final. A pergunta de Tesla pode ser ampliada sem reduzir o aparelho a apenas uma dessas tarefas.

### 2.2 Impulsos fracos podem ganhar efeito pela organização no tempo

Em **3 de junho**, Tesla organiza uma árvore de possibilidades: ressonância, carga de condensadores, ação magnética, comutação, retificação e emprego de outras fontes locais. A questão é acumular o efeito de impulsos recebidos à distância até operar um receptor. [S2, p.27]

O ponto fértil para nossa época é perguntar o que precisa permanecer coerente entre os impulsos. Em um sistema oscilatório, fase, frequência, perdas e tempo de observação determinam se as contribuições se reforçam. Em um sistema térmico, capacidade térmica e fuga de calor definem outra forma de acumulação. Um relé, um capacitor e um ressonador podem dar respostas semelhantes sob uma observação grosseira, embora seus estados e escalas temporais sejam distintos.

O caderno abre, portanto, uma família de modelos. O primeiro foi executado nesta rodada; os demais permanecem perguntas explícitas.

### 2.3 Tesla também registrava a dúvida dentro da construção

Na nota de **5 de junho**, a estimativa de comunicação por indução vem acompanhada da observação “This formula is very problematical”. Em 6 de junho, ele descreve limites concretos dos tubos que havia experimentado e propõe testar uma disposição de blindagem. A sequência mostra cálculo, limitação encontrada e nova tentativa de configuração. [S2, p.29]

O procedimento adotado aqui segue essa abertura: conservar a fórmula com sua dúvida, recuperar unidades e geometria e estudar o que muda quando introduzimos modelos mais completos. Substituir a dúvida do autor por certeza editorial perderia uma informação importante do próprio documento.

### 2.4 Um instrumento pode medir melhor justamente no ponto de equilíbrio

Em **8 de junho**, Tesla propõe comparar indutâncias com uma ponte e um telefone como detector de equilíbrio. No dia seguinte, examina um detector térmico de massa pequena; em 10 de junho calcula a expansão de uma coluna de mercúrio e conclui que as dimensões consideradas seriam pouco favoráveis. O início de 11 de junho volta a uma resistência de carbono de pequena massa. [S2, pp.31–33]

A continuidade conceitual é rica: aumentar a sensibilidade pode envolver cancelamento de fundo, redução da inércia térmica ou escolha de uma variável em que o efeito seja mais observável. Hoje poderíamos comparar leitura direta, ponte, detecção síncrona e integração, com o mesmo sinal de entrada e com ruído caracterizado. A seleção da arquitetura dependeria do que desejamos detectar e de quanto tempo podemos esperar.

## 3. O que o artigo de 1919 acrescenta

*The True Wireless* reúne retrospectiva técnica, defesa de prioridade e uma explicação do mecanismo que Tesla considerava responsável pela transmissão. Esses componentes devem permanecer identificáveis. Seu relato de encontros e disputas é testemunho do autor; a leitura deste artigo não o converte em verificação histórica independente. [S1]

Três ideias orientam o trabalho atual:

1. **Sintonia como relação entre partes.** Os diagramas encadeiam circuitos, capacidades, transformadores e receptores. A pergunta moderna é como os modos do conjunto mudam quando ligamos a fonte, o meio e a carga; a frequência de uma parte isolada não basta para descrever todo o sistema.
2. **Seletividade conjunta.** Tesla propõe receptores cujo acionamento dependa de várias componentes sintonizadas. A reconstrução atual é um detector de assinatura composta. Sua eficácia precisa ser calculada a partir da distribuição conjunta dos distúrbios, incluindo interferência correlacionada e perturbações de banda larga.
3. **Escolher a grandeza que realmente representa o efeito remoto.** Ao discutir corrente local e ação distante, ele questiona se a leitura da corrente da antena, sozinha, representa o desempenho útil. Uma experiência atual mediria também tensão e fase na entrada, potência real entregue à carga, energia armazenada e perdas. [S1, figuras 10, 14 e 20]

Tesla atribui os resultados que discute principalmente às correntes pela Terra e contesta explicações de propagação concorrentes. O próximo passo experimental proposto é identificar caminhos de transferência em um sistema definido: condução, acoplamento capacitivo, acoplamento indutivo e radiação. Essa decomposição permite estudar a hipótese em sua forma mais precisa. O modelo de duas malhas abaixo cobre somente uma dessas parcelas; não decide a propagação em escala terrestre.

## 4. Primeira exploração executada: acumulação coerente

Foi implementado um modelo linear de um modo ressonante, escrito para sua amplitude complexa lenta:

\[
\frac{da}{dt}=-(\gamma+i\Delta)a+F,\qquad U=|a|^2.
\]

Aqui, \(U\) é a energia média do modo, \(\gamma\) a taxa de perda da amplitude, \(\Delta\) a dessintonia e \(F\) a excitação. Com estado inicial nulo, a solução utilizada é analítica:

\[
a(t)=\frac{F}{\gamma+i\Delta}\left[1-e^{-(\gamma+i\Delta)t}\right].
\]

Os parâmetros são **escolhas sintéticas de GPT**: \(\gamma=1000\ s^{-1}\), \(F=1\ \sqrt{J}/s\), e três dessintonias: 0, 1000 e 5000 rad/s. Não foram extraídos de um aparelho histórico.

Em ressonância, o modelo tende a **1 µJ** de energia armazenada e alcança 95% desse valor em **3,676138 ms**. A constante de tempo da amplitude é 1 ms; depois de retirar a excitação, a constante de decaimento da energia seria 0,5 ms. Essa diferença evita confundir amplitude com energia.

Foram preservadas **30.003 linhas de resultados**, incluindo amplitude complexa, energia, potência de excitação do envelope, perdas e resíduo do balanço diferencial. A identidade conferida foi:

\[
\frac{dU}{dt}=2\operatorname{Re}(Fa^*)-2\gamma U.
\]

O resultado dá conteúdo calculável à pergunta de 1899: a acumulação depende da coerência temporal e das perdas. A forma de aproveitar a energia acumulada num detector real ainda exige representar a carga, seu limiar e sua influência sobre o ressonador.

![Acumulação no modelo de um modo](simulacao/acumulo.svg)

## 5. Segunda exploração: fonte, dois ressonadores e carga

Foi resolvido outro exemplo, independente do primeiro: duas malhas RLC lineares acopladas por indutância mútua. Os fasores de tensão e corrente são RMS.

\[
Z_1=R_1+j(\omega L_1-1/\omega C_1),\quad
Z_2=R_2+R_L+j(\omega L_2-1/\omega C_2),
\]

\[
I_1=\frac{V_s}{Z_1+(\omega M)^2/Z_2},\qquad
I_2=-\frac{j\omega M I_1}{Z_2},\quad M=k\sqrt{L_1L_2}.
\]

Foram escolhidos \(L_1=L_2=100\ \mu H\), \(R_1=R_2=0,5\ \Omega\), \(R_L=5\ \Omega\), \(V_s=1\ V\) RMS e capacidades de aproximadamente 25,3303 nF, que dão 100 kHz às malhas desacopladas. A varredura percorreu 70–130 kHz, em 2.401 frequências, para cinco coeficientes de acoplamento: **12.005 pontos completos**.

| Acoplamento k | Potência na carga a 100 kHz | Eficiência nessa frequência | Maior potência na grade | Frequência desse máximo |
|---:|---:|---:|---:|---:|
| 0 | 0 W | 0% | 0 W em toda a grade | Indeterminada: curva plana |
| 0,01 | 0,199594 W | 11,4124% | 0,199594 W | 100 kHz |
| 0,03 | 0,447167 W | 51,2458% | 0,447167 W | 100 kHz |
| 0,10 | 0,110693 W | 84,9889% | 0,167424 W | 96,375 kHz |
| 0,30 | 0,013857 W | 90,2109% | 0,142114 W | 88 kHz |

**A leitura útil é que potência entregue, eficiência e frequência escolhida respondem a perguntas diferentes.** Com tensão da fonte e carga fixadas neste exemplo, maior eficiência pode acompanhar menor potência útil. O sistema também desenvolve estrutura de modos acoplados que torna inadequado presumir que 100 kHz será sempre a melhor frequência para a mesma finalidade.

A eficiência acima é a razão entre potência na carga e potência real que entra nas malhas. Não inclui um inversor, fonte de alimentação, radiação, corona, eletrônica de controle nem retificação. A comparação usa tensão fixa; não usa potência de entrada fixa. Os dois modelos desta seção e da anterior não foram calibrados para representar o mesmo dispositivo.

Em cada ponto foi conferida a conservação:

\[
\operatorname{Re}(V_s I_1^*)=R_1|I_1|^2+R_2|I_2|^2+R_L|I_2|^2.
\]

O maior resíduo absoluto foi **6,11×10⁻¹⁶ W**, consistente com arredondamento numérico neste cálculo. Isso verifica o cálculo sob suas hipóteses; a adequação a um aparelho físico permanece outro problema.

![Potência e eficiência em duas malhas acopladas](simulacao/ressonadores.svg)

Uma revisão independente conferiu as equações e encontrou um erro de apresentação: a curva plana de k=0 havia recebido arbitrariamente a primeira frequência da grade como “máximo”. O resultado foi corrigido para frequência nula e estado explícito de máximo degenerado. Os cinco pontos em 100 kHz foram conferidos também por redução algébrica independente. A revisão e os dados completos acompanham o caderno.

## 6. O diálogo com resultados posteriores

Um exemplo primário de desenvolvimento posterior é o trabalho de Kurs e colaboradores, publicado em *Science* em 2007: os autores relatam transferência de 60 W com aproximadamente 40% de eficiência a distância superior a 2 m usando ressonadores magnéticos fortemente acoplados. O artigo identifica um sistema e condições experimentais; o resultado não qualifica automaticamente outro aparelho ou escala. [S5]

Em 2010, Kurs, Moffatt e Soljačić estudaram uma fonte acoplada a múltiplos receptores, com demonstração experimental e discussão da sintonia e das cargas. É uma ponte técnica concreta para perguntas sobre redes de ressonadores e distribuição de energia. Nossa simulação de duas malhas é didática e não reproduz os parâmetros desses experimentos. [S6]

A oportunidade de estudar Tesla hoje está em tornar suas perguntas mais discriminantes: reconstruir a configuração, medir a função de transferência complexa, separar modos e perdas, ajustar modelos e verificar onde cada descrição conserva capacidade preditiva. Esse trabalho permite tanto recuperar ideias férteis quanto formular hipóteses que não estavam explícitas no documento original.

### 6.1 O artigo de 1900: decisão local, memória e um sumidouro no céu

A leitura integral de *The Problem of Increasing Human Energy* acrescenta duas perguntas próprias ao caderno. Na página impressa 187, Tesla distingue o julgamento recebido de um operador distante da proposta de um aparelho que age sem instruções intermediárias e registra experiências capazes de alterar ações posteriores. A distinção oferece uma decomposição concreta para estudar agentes: origem da decisão, regra local, memória e efeito dessa memória no comportamento. O texto apresenta um plano concebido; não documenta ali a realização de todas essas capacidades. O estudo detalhado, inclusive as figuras e a fronteira de autoria na última página, está em [CADERNO_TESLA_1900.md](century_reading/CADERNO_TESLA_1900.md).

Nas páginas 201–202, há duas versões da pergunta energética. Primeiro, uma termopilha ligaria a Terra ao espaço frio: existe um sumidouro externo. Depois, o autor pergunta se poderia criar e manter uma região fria dentro do próprio ciclo. A primeira versão inspira uma investigação atual sobre resfriamento radiativo; a segunda exige contabilizar a energia de restaurar o sumidouro. A reconstrução preserva essa diferença antes de avaliar qualquer resultado.

Raman, Li e Fan relataram em 2019 um gerador termoelétrico com a face fria resfriada pela emissão para o céu e a face quente aquecida pelo ar. A demonstração noturna atingiu **25 mW/m² de potência elétrica**; **0,5 W/m²** foi apresentado como possibilidade de melhoria, não como resultado daquela demonstração. A correspondência com a pergunta de Tesla é uma inferência deste caderno, sem alegação de filiação histórica comprovada. [S7]

Um trabalho anterior de Raman e colaboradores demonstrou resfriamento radiativo sob luz solar: uma superfície chegou a 4,9 °C abaixo do ambiente, e a potência de resfriamento medida na temperatura ambiente foi 40,1 W/m². Esse último número é **fluxo térmico**, não geração elétrica. O balanço inclui emissão da superfície, radiação atmosférica, absorção solar e troca por condução e convecção. Esses termos oferecem instrumentos concretos para transformar a imagem de uma conexão com o espaço numa hipótese mensurável. [S8]

Para a versão fechada, um cálculo analítico adicional usa um motor e um refrigerador reversíveis entre 300 K e 250 K. Recebendo 100 J, o motor entrega 16,67 J e rejeita 83,33 J. Restaurar o sumidouro requer idealmente os mesmos 16,67 J. O ganho líquido desse ciclo ideal é zero; o resultado se aplica às hipóteses declaradas. Um fluxo externo, uma reação ou um estoque inicial exigem outro balanço. O cálculo racional exato e um caso ilustrativo com perdas estão em `century_reading/cold_sink_accounting.json`. Na página 204, Tesla reconhece que ainda não produziu sua máquina autoatuante e que o ganho do consumidor de ar líquido é compensado pela perda do produtor.

O caminho novo é comparar condições que façam diferença observável: acesso ao céu ou bloqueio térmico equivalente, emissividade espectral, temperatura de ambas as faces, potência na carga, transientes e recursos auxiliares. Não foi realizado ensaio físico desse dispositivo nesta rodada. A hipótese com reservatório externo permanece uma linha concreta de estudo, sustentada por uma demonstração moderna com potência delimitada.

## 7. Experiências a construir a partir das perguntas

| Pergunta reconstruída | Instrumento ou método atual | Resultado que tornaria o mecanismo observável | Estado |
|---|---|---|---|
| Como impulsos fracos se acumulam? | Modelo temporal, excitação com fase controlada e medida de decaimento | Curvas de crescimento e perda; dependência com dessintonia e duração | Modelo sintético de um modo executado |
| Como a carga altera a sintonia do conjunto? | Matriz de impedâncias, varredura de frequência e identificação de parâmetros | Modos, potência útil, eficiência e incerteza para cada carga | Modelo sintético de duas malhas executado |
| Uma assinatura composta melhora a seletividade? | Sinais de referência e interferentes com correlação controlada | Taxas de detecção e falso acionamento fora da amostra | Proposta; ainda não executada |
| Qual caminho transporta o efeito num arranjo ligado ao solo? | Medidas complexas de portas, campos e retorno; geometria e condutividade controladas | Previsões distintas para cada caminho e seu efeito na carga | Proposta; ainda não executada |
| Quanto uma redução da massa térmica ajuda um receptor? | Modelo C térmico/G térmico, ruído e resposta temporal | Sensibilidade, tempo de resposta e recuperação medidos conjuntamente | Proposta; ainda não executada |
| Como um sinal remoto governa um mecanismo local? | Reconstrução do estado do receptor e da sequência de comandos | Transições observáveis, recuperação e fonte de energia identificadas | Patente US613809A localizada; estudo integral pendente |

Uma simulação futura de propagação deve definir a região, condições de contorno, geometria, materiais e regime de frequência antes de extrapolar escala. A carga deve permanecer no problema: tensão sem carga, faísca, energia armazenada e trabalho entregue são observáveis diferentes.

## 8. Relação possível com GPT.2031

O caderno Tesla mantém seu objeto próprio. Algumas perguntas podem, depois, contribuir para a roupagem: sensibilidade acompanhada de recuperação, validade temporal de um estado, distinção entre energia de detecção e de atuação, identificação de fontes comuns e métricas que realmente representem o serviço útil.

Essas relações são propostas de GPT. Não há transferência de um “mecanismo Tesla” já validada para RAP1, drones DJI ou agentes. A integração deve indicar qual estrutura foi aproveitada e qual evidência foi obtida no sistema de destino.

## 9. Próxima entrada do caderno

1. Aprofundar as experiências propostas a partir do artigo de 1900, cuja leitura integral está preservada no adendo, mantendo contexto e autoria de cada afirmação.
2. Retomar *Colorado Springs Notes* na página PDF 29, continuando a nota iniciada em 11 de junho; as páginas ainda não lidas permanecem explicitamente abertas.
3. Localizar na compilação o fac-símile da US613809 e comparar com a fonte pública, preservando desenho, texto e sequência funcional.
4. Identificar no diário os experimentos que permitam ajustar parâmetros reais dos modelos. Os parâmetros sintéticos atuais não serão renomeados como históricos.
5. Desenvolver um ensaio discriminante de seletividade composta, incluindo ruído correlacionado e controles de fase.

## Referências e proveniência

- **S1.** Nikola Tesla, *The True Wireless*, *Electrical Experimenter*, maio de 1919. [PDF no acervo](https://drive.google.com/file/d/1DahwE3BDQ289YNvV55MWroKL-e-Mfp-I/view). SHA-256 `85649aae3ad0cd06e9b634e99f9e7a193d14f4e513014f12327c464ce5130368`. [Registro e imagens da edição](https://teslacollection.com/tesla_articles/1919/electrical_experimenter/nikola_tesla/the_true_wireless).
- **S2.** Nikola Tesla, *Colorado Springs Notes, 1899–1900*. Nolit, 1978; preparação pelo Nikola Tesla Museum; comentários científicos de Aleksandar Marinčić. [PDF no acervo](https://drive.google.com/file/d/13WaAlGsVPcY8LIQVk0KKDqLKsRuf9Eer/view). SHA-256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.
- **S3.** Nikola Tesla, *The Problem of Increasing Human Energy*, 1900. [PDF no acervo](https://drive.google.com/file/d/1BmqE5p2gxppCrz4rh-2sfw8z99XHkyon/view). SHA-256 `3a61393f75d52911d4b528c095641be64f92ed68ba1be81b51b38a30f4dcab1b`. Cobertura detalhada no adendo.
- **S4.** Nikola Tesla, US613809A, *Method of and apparatus for controlling mechanism of moving vessels or vehicles*, 8 de novembro de 1898. [Texto público da patente](https://patents.google.com/patent/US613809A/en). Consulta parcial nesta rodada; os trechos consultados não equivalem à leitura integral dos desenhos e reivindicações. Compilação do Drive: ID `19Hlhpk3foljuNsv4VS3FwD7XLeLSCBsu`, SHA-256 `5156f8888f24ae0ef4a2d113cac1d524b59ceaa6aa4c57a1c45565350c6975b5`.
- **S5.** Kurs et al. *Wireless power transfer via strongly coupled magnetic resonances*. *Science* 317:83–86, 2007. DOI [10.1126/science.1143254](https://doi.org/10.1126/science.1143254). [Resumo dos autores](https://pubmed.ncbi.nlm.nih.gov/17556549/). Resumo consultado; artigo integral não declarado lido.
- **S6.** Kurs, Moffatt e Soljačić. *Simultaneous mid-range power transfer to multiple devices*. *Applied Physics Letters* 96, 044102, 2010. DOI [10.1063/1.3284651](https://doi.org/10.1063/1.3284651). [PDF dos autores](https://www.mit.edu/~soljacic/two_device_wet_APL.pdf). Consulta de métodos e resultados iniciais; não declarada auditoria integral.
- **S7.** Raman, Li e Fan. *Generating Light from Darkness*. *Joule* 3, 2679–2686, 2019. DOI [10.1016/j.joule.2019.08.009](https://doi.org/10.1016/j.joule.2019.08.009). Resumo e destaques primários recuperados; abertura integral indisponível nesta rodada.
- **S8.** Raman et al. *Passive radiative cooling below ambient air temperature under direct sunlight*. *Nature* 515, 540–544, 2014. DOI [10.1038/nature13883](https://doi.org/10.1038/nature13883). [PDF dos autores](https://web.stanford.edu/group/fan/publication/Raman_Nature_515_540_2014.pdf). Resumo, balanço e início dos métodos consultados; não declarada leitura integral das 11 páginas do PDF com material suplementar.

Código, resultados completos, revisão, inventário, registros de leitura e hashes integram a entrega. Experimentos físicos realizados nesta rodada: **zero**.
