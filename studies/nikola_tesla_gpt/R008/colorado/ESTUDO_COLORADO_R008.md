# Caderno Tesla — Colorado Springs — R008

## Recorte e método de leitura

Esta passada cobre integralmente **PDF101–108, páginas impressas 106–113**, da edição de 1978 de *Colorado Springs Notes*. A PDF101 inicia **25 de julho de 1899**; a PDF108 termina no meio da entrada de 30 de julho. A leitura anterior havia deixado a retomada na PDF101, sem antecipar seu conteúdo. A fonte local mantém SHA256 `b052ab109cf66420b4d5730f4b9ff97618dd23769ea58db51ff436e6e16b70e5`.

Foram lidas sequencialmente as **390 linhas de extração**, inspecionadas as oito imagens completas e quatro imagens em maior resolução para fórmulas e números. O texto extraído conserva os erros de reconhecimento; as notas visuais registram o que foi conferido no impresso. A edição consultada não substitui o manuscrito autógrafo. As contas desta rodada são reconstruções condicionais, sem medição física nova ou simulação do aparato.

## 1. A configuração em repouso e a configuração em oscilação

Em 25 de julho, Tesla ajusta novamente o secundário de 35 espiras. O máximo relatado ocorre com os dois cabos primários em paralelo, 78 jarros por lado e algumas espiras adicionais de regulagem. Ele estima a indutância primária em 85 µH e combina jarros antigos e novos para obter aproximadamente 0,1383 µF. A fórmula de um oscilador LC fornece período próximo de 21,54 µs e frequência próxima de 46,42 kHz. Esses números vêm do modelo e dos parâmetros descritos. [PDF101]

Tesla então insere na equação uma capacitância secundária anteriormente medida em repouso, 3600 cm históricos, e infere uma indutância de aproximadamente 2,939 milhões de centímetros históricos. Ele próprio qualifica o princípio dessa estimativa. A discrepância o leva a perguntar se a capacitância relevante para a vibração coincide com a medida em repouso, ou se o secundário respondeu a uma oitava. Ao unir os cabos primários em série, encontra resultado inferior; considera também funcionamento do arco e menor força eletromotriz induzida. [PDF101–102]

A contribuição para o caderno é uma pergunta sobre **transferência de calibração entre condições de uso**. Um valor obtido num procedimento não informa sozinho sua adequação a outra dinâmica. Numa reconstrução atual, seria útil comparar impedância e fase em função da frequência, distribuição de tensão e configurações de acoplamento. Isso permitiria confrontar explicações distintas para a discrepância, em vez de promover a hipótese de capacitância efetiva à condição de causa única já demonstrada.

## 2. Uma resposta visível não identifica toda a cadeia causal

Ainda em 25 de julho, o texto relaciona a intensidade dos arcos no secundário às faíscas nos para-raios. Tesla acrescenta uma esfera à ligação de terra, esperando aumentar a resposta dos para-raios; relata intensificação. Também descreve o rompimento de um fusível após cerca de cinco minutos e o interpreta como indicação de potência tomada da alimentação. O recorte fornece essas observações e suas interpretações, sem registros instrumentais independentes de tensão, corrente ou energia. [PDF102]

Em 26 de julho, considera a analogia mecânica de uma ligação mais frouxa para que a bobina adicional manifeste sua própria oscilação. Uma pequena bobina intermediária altera a conexão. Em 27 de julho, compara formas de interrupção do arco: reduzir o tempo de condução pode aliviar o curto-circuito do transformador, mas também reduzir o intervalo em que o primário oscila. A escolha envolve efeitos concorrentes, e Tesla registra mudança de opinião sobre a economia de um ou vários intervalos de descarga. [PDF102–104]

Esses trechos permitem conservar **qual variável melhorou, sob qual objetivo**. Uma configuração pode reduzir uma perda e também reduzir transferência útil. “Melhor” precisa permanecer ligado ao critério observado: intensidade, energia tomada, regularidade, manutenção ou intervalo de condução. Essa leitura conversa com as escolhas da GPT.2031 sem transformar uma analogia histórica num teste do sistema moderno.

## 3. O relógio participa do detector

Em 28 de julho, Tesla descreve a amplificação dos efeitos de perturbações fracas por um condensador e dispositivos sensíveis cuja resistência muda com a excitação. A posição de um dispositivo é revista; outro é substituído por apresentar maior resistência excitada; a bobina de saída passa a ter 5120 espiras. Os estados e componentes da cadeia de recepção são parte da observação. [PDF104–105]

O recorte fornece duas taxas: aproximadamente 24 rotações por minuto para os dispositivos sensíveis e 72 interrupções por segundo. Uma roda de 180 dentes e os eixos são movidos por mecanismo de relógio. Sob a hipótese de um evento por dente, 72 eventos por segundo correspondem a 24 rotações por minuto da roda: 2,5 segundos por volta e 180 eventos por volta. É uma compatibilidade aritmética entre taxas declaradas, não uma medição da fase relativa ou da precisão do mecanismo. [PDF105]

Esse detalhe aproxima o texto da pergunta sobre epoch e tempo. O relógio organiza momentos em que o aparelho muda de estado, mas conhecer sua taxa média não determina em qual dente, posição ou fase ocorreu um sinal. Para relacionar observadores seria necessário preservar tanto a referência temporal quanto o estado instrumental e a história de recuperação.

Tesla também atribui uma detecção a descargas a cerca de 500 milhas, estimando a distância pelo comportamento periódico conforme a tempestade se afastava. A estimativa pertence ao registro histórico. O trecho não inclui localização independente de cada descarga nem tabela de tempos que permita reproduzir essa distância. Uma continuação experimental útil compararia sinais recebidos com eventos de referência e examinaria perdas, falsos eventos e recuperação do detector.

## 4. Mesma frequência nominal, outra configuração e outra resposta

Em 29 de julho, a bobina adicional passa de 260 para cerca de 500 espiras. Tesla espera favorecer a oscilação própria e inicialmente encontra resposta com aproximadamente 0,01336 µF e 280 µH no primário. A frequência LC reconstruída é **82.288,26 Hz**, próxima dos 82.300 Hz impressos. O aumento do número de espiras oferece razão quadrática de 3,698 sob geometria semelhante, compatível com a estimativa grosseira de “quase quatro vezes”. [PDF105]

Os efeitos obtidos ainda parecem menores que o esperado. Tesla quadruplica a capacitância mantendo a indutância; a frequência nominal cai pela metade e o resultado piora. Em seguida conserva a capacitância maior e reduz a indutância a um quarto, retomando o produto LC inicial. Relata então descargas mais fortes e maior energia disponível da alimentação. [PDF106]

O contrafactual aritmético é preciso: substituir **C por 4C e L por L/4** mantém \(T=2\pi\sqrt{LC}\). Contudo, a impedância característica ideal \(\sqrt{L/C}\) cai a um quarto e a energia capacitiva, **se a tensão for a mesma**, aumenta quatro vezes. Logo, uma mesma frequência nominal pode corresponder a configurações e reservas de energia diferentes. O relato de maior potência da alimentação permanece relato do autor; o cálculo de energia armazenada não o converte em medição reproduzida.

Para a Local Relativity, isso oferece uma distinção útil: **uma marca temporal pode permanecer semelhante enquanto outros aspectos da configuração mudam**. O rastro precisa registrar quais aspectos foram comparados. Também impede que a igualdade de uma característica observada seja tratada como identidade integral entre epochs.

## 5. Expectativas, explicações alternativas e revisões preservadas

A entrada de 29 de julho mantém perguntas abertas. Tesla considera explicações alternativas para uma lâmpada que se torna mais brilhante; discute influência eletrostática e aumento ressonante. Atribui provisoriamente coloração avermelhada a materiais ou condições locais. Ao relatar uma aparência de bola acima da bobina, admite que pode ser efeito óptico de várias descargas. [PDF106]

Em 30 de julho, descreve descargas longas na bobina adicional sem faíscas nos para-raios. Interpreta a ausência como indicação de força eletromotriz por comprimento de solo insuficiente para transpor aqueles intervalos. Esse diagnóstico usa o limiar do detector: ausência de uma manifestação observável não especifica, por si, ausência de toda perturbação. Acrescenta esferas e reajusta a bobina reguladora; a entrada continua além da página final desta passada. [PDF108]

Essas passagens cabem num registro que preserve expectativa, alteração executada, resposta e interpretação posterior. Quando a explicação muda, a previsão anterior continua disponível para entender o que a nova observação ensinou.

## 6. Contas conferidas e ambiguidades conservadas

O script `audit_quantities.py` produz oito grupos em `quantities_audit.json`. Duas discrepâncias impressas foram confirmadas visualmente: na PDF102, 4×2.939.000 dá 11.756.000, enquanto a edição apresenta 11.765.000; na PDF106, 16×0,00334 dá **0,05344 µF**, enquanto a edição imprime 0,05284 µF. A origem histórica desses erros não foi estabelecida.

Na PDF107, Tesla compara jarros novos e antigos, rompe alguns para verificar espessura e estima maior capacidade indutiva específica do vidro novo. A razão de capacitâncias 65/90 e a espessura aproximadamente dupla dariam razão de permissividades 13/9 **se as áreas efetivas fossem iguais**, na aproximação plana. As geometrias não são suficientemente descritas e as alturas de enchimento já diferem; o ganho material de 44,4% exige essas condições adicionais. As razões de capacidade para 18, 20 e 25 jarros por tanque são reconstruídas, sem inferir automaticamente as previsões de energia entregue.

A PDF108 usa literalmente “reduziu o período” ao acrescentar uma esfera, mas também afirma que a vibração continuava rápida demais. A terminologia foi conservada como ambiguidade: num LC com L fixo, aumentar C aumenta o período; o conjunto real também muda geometria e conexão. O caderno não corrige silenciosamente o texto.

**Retomada:** PDF109, página impressa 114, continuação de 30 de julho de 1899. O último trecho lido descreve descargas curvas entre a bobina adicional e o secundário e termina antes da conclusão dessa descrição. Publicação remota será realizada pelo agente principal.
