# Nikola Tesla — US613809A: comando, estado e recuperação

Estudo técnico R002, 13 de dezembro de 2026. Recorte documental fechado: **US613809A, treze páginas**, sendo cinco folhas de desenhos e oito páginas de especificação e reivindicações. Não é uma declaração de leitura integral da compilação de 499 páginas.

## 1. Resultado do estudo

A patente sustenta uma arquitetura de telecontrole mais elaborada que um interruptor remoto. Um receptor sensível desencadeia uma cadeia de relés e escapamento; cada evento recebido avança uma sequência mecânica de quatro posições. Essa sequência seleciona dois sentidos do motor de direção, intercalados com dois estados em que o leme conserva o ângulo atingido. Baterias embarcadas alimentam a ação. Um mecanismo próprio restaura o detector após o evento. Contatos solidários ao leme limitam sua excursão e podem interromper a propulsão; duas lâmpadas permitem ao operador consultar aproximadamente a posição do leme. [S1: especificação, pp. 4–7; figs. 3–10]

A hipótese inicial foi confirmada quanto a recepção seletiva, estado persistente, energia local e recuperação de componentes. Foi **apenas parcialmente confirmada quanto à reconstrução do estado pelo operador**: a indicação luminosa é aproximada, não representa todo o estado interno, e a patente não descreve uma confirmação individual de cada evento nem uma rotina explícita de ressincronização após uma recepção perdida ou excedente. [S1: pp. 5–7; avaliação analítica abaixo]

O avanço conceitual que este recorte oferece ao estudo da GPT.2031 é preciso: **um componente pode retornar à condição de receber o próximo comando sem que o sistema inteiro tenha recuperado a correspondência entre intenção, comando recebido e ação efetiva**. Essa é uma inferência desta leitura, não uma frase nem uma reivindicação de Tesla.

## 2. Fontes, identidade e alcance

| Fonte | Identidade | Uso nesta passada |
|---|---|---|
| S1 — original do acervo | `19Hlhpk3foljuNsv4VS3FwD7XLeLSCBsu.pdf`, compilação de 499 páginas; SHA-256 `5156f8888f24ae0ef4a2d113cac1d524b59ceaa6aa4c57a1c45565350c6975b5` | Páginas PDF 340–352 lidas integralmente; páginas limítrofes usadas somente para localizar o recorte |
| S1a — recorte preservado | `US613809A_recorte_original.pdf`; 13 páginas; SHA-256 `11dfaff763e65a83972ccf97f169faba1ab47be9e078dff963eff142cc7b58aa` | Extração das páginas originais; nenhum conteúdo original foi alterado |
| S2 — publicação pública da mesma patente | [Google Patents: US613809A](https://patents.google.com/patent/US613809A/en) | Conferência bibliográfica e acesso ao fac-símile público |
| S2a — fac-símile público | [PDF US613809](https://patentimages.storage.googleapis.com/6b/b5/5d/3dc49d9a2758de/US613809.pdf); SHA-256 `b92da6bad46cca996f7ecc99a16a87bdd38d12b3e04a0fce11cc5f033aed849b` | Texto extraído completo confrontado; desenhos comparados em conjunto e fig. 10 em detalhe; pp. impressas 5–8 também conferidas visualmente |

Número da patente: **613,809**. Inventor: Nikola Tesla. Depósito: **1º de julho de 1898**. Publicação/concessão inscrita no documento: **8 de novembro de 1898**. A especificação identifica a série **684,934**. [S1: primeira página de especificação; S2]

O exemplar do acervo e o fac-símile público são representações digitais diferentes da mesma patente; seus hashes diferem. O confronto é documental e visual, não uma alegação de identidade binária nem uma confirmação independente de desempenho físico. A seção intitulada “Abstract” na página agregadora inclui um resumo com referência britânica; o estudo operacional privilegia a especificação US e seus desenhos.

### Mapa preciso da leitura

| PDF da compilação | PDF do recorte | Conteúdo lido |
|---|---:|---|
| 340 | 1 | Folha 1, figura 1: planta do barco, motores, baterias e mecanismos |
| 341 | 2 | Folha 2, figura 2: seção longitudinal, receptor elevado, quilha e transmissão mecânica |
| 342 | 3 | Folha 3, figuras 3 e 9: circuitos no barco e estação do operador |
| 343 | 4 | Folha 4, figuras 4–8: relés, escapamento e inversão do detector |
| 344 | 5 | Folha 5, figura 10: esquema dos circuitos e dos contatos |
| 345–352 | 6–13 | Especificação impressa 1–8, incluindo todas as treze reivindicações |

As imagens das treze páginas foram inspecionadas. O OCR das oito páginas de texto foi lido sequencialmente, em blocos completos por página, como apoio à imagem. Uma tentativa de mostrar duas imagens de uma vez foi truncada; essas páginas foram depois abertas individualmente e verificadas. O ledger registra essa correção e distingue leitura de extração mecânica. Páginas 1–339 e 353–499 da compilação ficam **fora da cobertura integral desta passada**.

## 3. Hipótese mais forte, registrada antes da avaliação

O arquivo `HIPOTESE_INICIAL.md` antecede a leitura integral: a patente poderia descrever um receptor seletivo que aciona uma sequência interna persistente, usa energia embarcada e oferece observação/restabelecimento suficientes para recuperar a condução. O teste adverso foi fixado antes: seleção absoluta ou relativa; evento perdido ou excedente; o que o operador observa; o que se restaura; origem da energia; diferença entre mecanismo descrito, reivindicação e promessa de desempenho.

| Parte da hipótese | O que a fonte sustenta | Avaliação |
|---|---|---|
| Recepção seletiva | Ajuste dos períodos do emissor e receptor; resposta à frequência correspondente ou harmônica; preocupação com fontes estranhas | Sustentada como projeto e alegação do autor; sem curva de seletividade medida |
| Estado persistente | Cilindro com contatos e isolantes avança em quartos de volta; o leme mantém o ângulo quando os dois relés de direção estão inativos | Sustentada documentalmente |
| Energia local | Baterias locais para detecção/relés e bateria principal para motores | Sustentada explicitamente |
| Recuperação do receptor | Inversão física do recipiente de partículas e auxílio mecânico para soltar a armadura do relé | Sustentada explicitamente |
| Retorno observável | Lâmpadas consultadas por sequência de comandos indicam o leme de maneira geral; sinais visuais diurnos auxiliam a condução | Sustentada de modo parcial |
| Ressincronização completa após falha de recepção | Nenhuma rotina explícita localizada nas treze páginas | Não estabelecida pelo documento |
| Navegação autônoma a bordo | Decisões de curso e duração de comando pertencem ao operador remoto no exemplo | Não estabelecida pelo documento |

## 4. Reconstrução funcional

### 4.1 Recepção e sintonia

Tesla começa comparando o sistema com comandos por cabos, cuja extensão, manutenção e liberdade de movimento ele considera limitantes. Expõe diferentes meios de exercer influência à distância: indução, circuitos com terminal elevado e ligação à terra, corrente através do solo, e oscilações que se propagam pelo espaço. Essas alternativas pertencem à apresentação geral; não devem ser fundidas numa única realização como se todos os modos fossem usados simultaneamente. [S1: pp. 1–2]

No barco detalhado, o caminho receptor inclui terminal elevado **E′**, condutor **C′**, dispositivo sensível **A′** e ligação **A″** à quilha metálica **B′**. O receptor é preferencialmente ajustado ao período da fonte, ou a um harmônico. A descrição pede bom isolamento do condutor e prefere terminal de grande superfície colocado alto, ressalvando que essas disposições não são sempre necessárias. Não informa uma frequência numérica, largura de banda, potência radiada, distância operacional garantida ou orçamento de enlace. [S1: p. 4; figs. 2, 3, 9, 10]

Há duas seleções distintas. A primeira discrimina qual receptor responde ao emissor, por ajuste de oscilação. A segunda decide que função local será ativada por um evento recebido, pela posição do comutador. A afirmação de que cinquenta, cem ou mais receptores poderiam ser selecionados aparece como declaração do inventor; a patente não traz registros suficientes para transformar esse número em desempenho reproduzido nesta bancada. [S1: p. 3]

### 4.2 Detector: pequena influência, comutação de energia local

O detector descrito contém partículas condutoras, por exemplo metal oxidado, em um cilindro metálico com cabeças isolantes e haste central. Ele integra um circuito com bateria **a′** e relé **a**. Na explicação de Tesla, a perturbação elétrica reduz fortemente a resistência do material e deixa passar corrente local suficiente para acionar o relé. A explicação da condução entre partículas é uma explicação histórica do autor; este estudo não a converte em uma caracterização microscópica moderna demonstrada. [S1: pp. 2–4; fig. 8]

O ponto arquitetural documentado é a separação entre a influência recebida e a energia de atuação. O sinal remoto não é apresentado como fonte da potência mecânica do barco. A bateria principal **E** alimenta o motor de propulsão **D** e o motor de direção **F**; baterias menores participam dos circuitos de relés. [S1: pp. 4–6; fig. 10]

### 4.3 Restauração do detector

Quando o relé **a** atua, fecha um segundo circuito, com bateria **b′** e eletroímã **f**. O mecanismo de escapamento permite o avanço do trem de relógio. O eixo do seletor avança um quarto de volta; outro eixo engrenado realiza meia volta e prepara uma mola. Próximo do final desse movimento, a liberação de um batente permite que o cilindro do detector se inverta rapidamente de ponta a ponta. [S1: p. 4; figs. 4–8]

Essa inversão faz as partículas caírem por um percurso repetido e pretende devolver ao detector sua condição resistiva anterior. Tesla também descreve uma haste que levanta ligeiramente a armadura do primeiro relé. A razão é específica: uma corrente residual pequena poderia ser insuficiente para atrair a armadura em repouso, mas suficiente para mantê-la presa depois de atraída. A restauração elétrica pretendida ganha, portanto, auxílio mecânico. [S1: p. 5]

Uniformidade de tamanho, forma, massa e superfície das partículas, estabilidade do gás e ausência de umidade aparecem como fatores relevantes à repetibilidade. O autor declara milhares de operações sem irregularidade ou falha; o recorte não fornece série de ensaios, número exato, condições ambientais, duração, taxa de eventos ou critérios de falha. A declaração merece registro, mas continua sendo **declaração documental de desempenho**, não medição desta passada. [S1: pp. 3, 5]

### 4.4 Seleção, leme e retenção

No eixo que avança um quarto de volta está o cilindro isolante **j**, com dois contatos condutores em posições opostas e espaços isolantes intermediários. Um contato ativa um relé de direção; o outro ativa o relé oposto. Nos intervalos isolantes, ambos permanecem inativos. O motor **F** move o leme por transmissão com rosca e engrenagens. [S1: pp. 4–5]

O operador produz eventos sucessivos ao mover uma manopla em um único sentido, através de quatro posições. A operação detalhada alterna: mover o leme para bombordo; reter; mover para estibordo; reter. A duração da permanência no estado ativo determina até onde o leme se move, dentro dos limites do mecanismo. Para continuar no mesmo sentido após uma retenção, o operador passa rapidamente pelos estados intermediários, reduzindo o efeito da breve atuação contrária. [S1: pp. 6–7]

O texto possui uma inconsistência de identificação dos relés, examinada na seção 7. Por isso, esta reconstrução usa **funções direcionais** em vez de afirmar uma associação única entre K′/K″ e bombordo/estibordo.

### 4.5 Propulsão, extremos e caminho de volta do leme

O disco de contatos ligado mecanicamente ao leme incorpora dois circuitos com papéis diferentes. Um conjunto governa o motor de direção; o outro governa o motor de propulsão. A passagem de uma escova para um segmento isolante interrompe a corrente de direção no extremo, impedindo mais movimento naquele sentido. A ligação oposta continua disponível, permitindo trazer o leme de volta. A descrição usa cerca de **45°** como limite conveniente, não como medida de um ensaio relatado. [S1: p. 6]

A propulsão permanece energizada enquanto o leme está reto ou dentro de determinada faixa. Se os segmentos curtos forem isolados conforme o arranjo descrito, o movimento até a região extrema também interrompe a propulsão. O exemplo de partida começa com o leme para estibordo e a propulsão interrompida; deslocar o leme traz uma escova novamente ao segmento condutor e faz o barco partir. [S1: pp. 5–7; reivindicação 12]

Assim, **parar o motor de direção, parar a propulsão e restaurar o detector são três operações diferentes**. A retenção de um ângulo do leme não implica barco parado. A preservação de um caminho para girar o leme no sentido contrário não equivale a retorno automático ao ponto de partida.

### 4.6 Função auxiliar e retorno visual

O motor auxiliar **m** está em série com a armadura do motor de direção, mas gira sempre no mesmo sentido. Uma mola se opõe ao avanço. Em atuações ordinárias curtas, o mecanismo auxiliar recua até um batente ao cessar a corrente. Uma sucessão suficientemente rápida de comandos pode acumular avanço no mecanismo auxiliar, enquanto os sentidos alternados do motor de direção têm, segundo o texto, efeito desprezível sobre o leme. [S1: pp. 6–7; reivindicação 13]

Ao chegar a um contato, o auxiliar acende uma ou ambas as lâmpadas **q**, conforme a posição de escovas em relação ao segmento solidário ao leme. Tesla descreve expressamente essa indicação como determinação do leme “de maneira geral”. As luzes podem ser coloridas e consultadas pelo operador; sinais pintados em cores vivas ajudam durante o dia. Mais avanço permite acionar outro circuito auxiliar. A patente não quantifica a janela temporal que separa condução normal, consulta das luzes e atuação adicional. [S1: p. 6]

A hipótese de independência entre uma sequência rápida e a posição do leme depende, portanto, da dinâmica dos dois mecanismos. Há descrição funcional; não há aqui curva de resposta, tolerâncias, margem de velocidade ou demonstração de que qualquer sequência rápida seja inofensiva à direção.

## 5. Máquina de estados conceitual e observabilidade

Esta seção é uma **reconstrução analítica contemporânea**, baseada nas pp. 4–7. Não é código de Tesla nem modelo físico validado. Representa o seletor, não todo o barco.

| Estado conceitual | Posição operacional da manopla, seguindo p. 7 | Saída de direção | Próximo evento efetivamente recebido |
|---|---|---|---|
| N0 | u′ | Dois relés inativos; reter ângulo | P |
| P | t | Mover leme para bombordo, se o contato de limite permitir | N1 |
| N1 | u | Dois relés inativos; reter ângulo | S |
| S | t′ | Mover leme para estibordo, se o contato de limite permitir | N0 |

```mermaid
stateDiagram-v2
    direction TB
    state "N0 · reter ângulo" as N0
    state "P · mover a bombordo" as P
    state "N1 · reter ângulo" as N1
    state "S · mover a estibordo" as S
    N0 --> P: evento recebido
    P --> N1: evento recebido
    N1 --> S: evento recebido
    S --> N0: evento recebido
```

A transição é disparada por **evento recebido e convertido pelo mecanismo**, não simplesmente por uma intenção do operador. A distinção produz um teste lógico importante. Se `q` representa a fase do seletor, a descrição ideal sugere `q seguinte = (q atual + 1) mod 4`. A manopla do operador tem sua própria contagem. Um evento perdido ou indevidamente acrescentado altera a diferença entre as duas fases. A patente não fornece um identificador absoluto de comando ou uma confirmação por evento para corrigir automaticamente essa diferença. Isso é uma consequência do mecanismo descrito, não um resultado de ensaio.

Mesmo que quatro eventos de diferença restaurassem a fase do seletor módulo quatro, isso não garantiria a recuperação do ângulo do leme, da trajetória ou da posição do mecanismo auxiliar. O estado físico é maior que o contador. Uma representação mínima para raciocínio precisaria incluir fase do seletor, ângulo do leme, posição do auxiliar, prontidão do detector e energia disponível. Essa lista é uma proposta de modelagem; a patente não a formaliza.

Os dois estados N0 e N1 possuem a mesma saída de direção — relés inativos — mas têm próximos comandos diferentes. As lâmpadas informam a posição do leme, e não explicitamente a fase do comutador. Logo, o sistema dispõe de **observação parcial**, sem que a leitura permita provar observabilidade completa do seu estado. A afirmação do autor de que o operador pode executar certas funções sem ver o barco depende da regularidade de funcionamento que ele afirma; não apresenta um mecanismo adicional de localização ou percepção a bordo. [S1: fim da p. 6 e começo da p. 7]

### Ausência de novos eventos

Pela descrição, se a recepção cessar em N0 ou N1, o leme permanece no ângulo e a propulsão pode continuar ligada dentro da faixa condutora. Se cessar durante uma posição ativa, o motor de direção pode seguir até o contato de limite, onde a corrente é interrompida; a propulsão também pode ser interrompida pela geometria de contatos descrita. São inferências condicionais ao funcionamento normal dos mecanismos. A patente não chama isso de detector de perda de comunicação e não descreve temporizador de enlace, alarme de ausência de comando, parada universal ou retorno automático.

## 6. O que exatamente retorna

| Recuperação ou retorno | Evidência | Alcance |
|---|---|---|
| Detector volta a oferecer alta resistência | Inversão do cilindro e redistribuição das partículas | Prontidão para outro evento; não certifica a ação anterior |
| Armadura do relé se solta | Haste auxiliar impede retenção por corrente residual | Recuperação local de um elemento da cadeia |
| Auxiliar retorna ao batente | Mola oposta ao motor m após atuação ordinária | Retorno de uma posição mecânica específica |
| Leme pode voltar do extremo | A interrupção limita um sentido e deixa o oposto disponível | Reversibilidade funcional de direção |
| Operador recebe informação | Lâmpadas e sinais visuais do barco | Indicação aproximada, dependente de visibilidade e operação |
| Contagens emissor/receptor se ressincronizam após erro | Procedimento explícito não localizado | Não demonstrado pela patente |
| Barco regressa sozinho a origem ou destino | Percepção e planejamento de bordo não descritos | Não demonstrado pela patente |

## 7. Confronto de rótulos e limites internos

### 7.1 Divergência K′/K″ confirmada nos dois exemplares

Na **página impressa 5**, a descrição geral associa K′ ao movimento para bombordo e K″ ao movimento para estibordo. Na **página impressa 7**, a sequência operacional fecha K″ para mover a bombordo e K′ para mover a estibordo. Também na página 7, o estado inicial fala em um circuito disponível por K′, enquanto o passo seguinte descreve K″ como o circuito acionado. Os sinais de prima foram conferidos visualmente no acervo e no fac-símile público: o problema não foi produzido apenas pelo OCR.

Os desenhos sustentam a existência dos dois caminhos de direção e a sequência funcional. A passagem não autoriza escolher silenciosamente um conjunto de rótulos como correto. Por isso, o caderno preserva a divergência e a máquina conceitual identifica as funções. Um futuro esquema elétrico destinado à reprodução teria de resolver essa identidade contra desenho, continuidade de circuitos e funcionamento, antes de ser tratado como especificação executável.

### 7.2 Frase de permanência da manopla

No final da página impressa 6, o texto identifica u/u′ como posições de repouso de direção e repete u/u′ na frase sobre permanecer apenas o tempo necessário. A operação detalhada da página 7 distingue claramente posições ativas e posições de retenção. O caderno registra a tensão editorial e utiliza a sequência operacional completa; não emenda o fac-símile nem apresenta a emenda como texto original.

### 7.3 Fontes de perturbação reconhecidas pelo próprio inventor

O texto pede reduzir centelhamento e oscilações nos contatos, afastar relés de correntes fortes do detector e evitar que a própria atuação afete o elemento sensível. Esse reconhecimento é técnico e concreto: o circuito de ação pode gerar perturbações no circuito de percepção. A patente recomenda disposições construtivas, mas não apresenta ensaios quantitativos de compatibilidade eletromagnética. [S1: p. 6]

## 8. Todas as treze reivindicações, lidas e classificadas

Esta tabela resume o conteúdo técnico, sem avaliar validade jurídica, prioridade histórica ou suficiência legal.

| Nº | Núcleo técnico reivindicado | Página impressa |
|---:|---|---|
| 1 | Controle de propulsão, direção e outros mecanismos por ondas ou perturbações conduzidas ao veículo pelos meios naturais | 7 |
| 2 | Região de ondas ou perturbações que atua à distância nos dispositivos de controle | 7 |
| 3 | Versão que explicita ondas ou perturbações elétricas | 7–8 |
| 4 | Circuito de bordo sensível a perturbações de caráter definido e tornado ativo ou inativo por elas | 8 |
| 5 | Combinação da fonte, veículo móvel, mecanismos e aparelho de controle acionado à distância | 8 |
| 6 | Combinação com circuito e meios de controle tornados ativos ou inativos pela influência distante | 8 |
| 7 | Fonte com início/interrupção e circuito sensível que controla propulsão e direção | 8 |
| 8 | Receptor sensível controlando circuitos locais de propulsão e direção | 8 |
| 9 | Receptáculo com material sensível, como partículas metálicas oxidadas, invertido após ativação elétrica | 8 |
| 10 | Eletroímã no circuito do material comandando a inversão do receptáculo | 8 |
| 11 | Motor, eletroímã e escapamento que permitem meia volta do receptáculo | 8 |
| 12 | Contatos solidários à direção que, em determinadas posições, interrompem a propulsão, integrados ao comando remoto | 8 |
| 13 | Motor auxiliar no circuito da direção, sempre no mesmo sentido, controlando outros circuitos locais | 8 |

Nenhuma dessas reivindicações descreve um algoritmo de interpretação de cena, localização geográfica a bordo, reconhecimento de pessoas, busca de rota, aprendizado ou retorno automático à base. Essa ausência é restrita a **esta patente** e não é uma afirmação sobre toda a obra de Tesla.

## 9. Uso contemporâneo do estudo, com atribuição delimitada

| Elemento documentado | Refinamento proposto para GPT.2031 | Status da transferência |
|---|---|---|
| Seletor avança por eventos e depende de fase | Distinguir comando emitido, recebido, aceito e efetivado; testar perda e duplicação | Hipótese de arquitetura contemporânea |
| Detector retorna, mas o seletor conserva estado | Registrar validade por componente; um reset local não restaura automaticamente o estado global | Inferência funcional do caso |
| Parar direção e parar propulsão são circuitos distintos | Descrever precisamente que ação cada proteção interrompe e o que continua ativo | Proposta de contrato operacional |
| Lâmpadas indicam apenas parte do estado | Separar observação direta, estimativa e estado não observado; não transformar silêncio em confirmação | Proposta de observabilidade |
| Atuação pode perturbar recepção | Verificar se a própria ação contamina as evidências usadas para confirmar seu êxito | Analogia de pesquisa, sem identidade física presumida |
| Fonte de comando e energia de ação são diferentes | Separar autorização/informação recebida da disponibilidade energética e operacional | Analogia de arquitetura |
| Limite de excursão mantém sentido de retorno | Projetar recuperação por estado de componente; documentar a condição que mantém o caminho de volta | Princípio a testar em outro domínio |

Esses refinamentos não tornam Tesla autor de protocolos digitais modernos. Preservam o mecanismo original e usam conhecimentos atuais para formular perguntas que o documento, por si, não responde.

## 10. Perguntas de ensaio reservadas, sem execução nesta passada

1. Se um evento falhar, que combinações de fase, leme e auxiliar podem resultar? Uma indicação luminosa distingue todas elas?
2. Se um evento extra surgir por centelhamento ou interferência, qual evidência permitiria detectá-lo?
3. Qual tempo de restauração do detector permite separar eventos sucessivos? Uma perturbação prolongada poderia gerar nova atuação após o reset?
4. Que intervalo de cadência aciona o auxiliar sem deslocar significativamente o leme? Como varia com energia, atrito e carga?
5. O que ocorre com interrupção de comunicação em cada estado, incluindo nos limites de direção e na região de propulsão ativa?
6. Que partes continuam recuperáveis quando uma lâmpada, bateria, contato ou elemento mecânico falha?

Essas perguntas são um programa de validação futura. Nenhum experimento físico, simulação dinâmica ou execução de instrução histórica foi realizado aqui. Não há promoção de intenção ou plausibilidade a resultado medido.

## 11. Fechamento do recorte

**Concluído:** localização exata da patente, leitura das treze páginas do original, inspeção dos dez desenhos, leitura das treze reivindicações, confronto com a publicação pública, hipótese inicial preservada, reconstrução funcional, máquina de estados conceitual com limites, divergências de rótulos registradas e ledger de cobertura.

**Permanece aberto:** desempenho físico reproduzido, números de alcance/confiabilidade/energia, sincronização após perda de eventos e solução definitiva das divergências de rótulos para uma reprodução elétrica. Nenhum desses itens impediu fechar a leitura documental; nenhum foi preenchido por suposição.

O arquivo `read_ledger.json` é o registro granular de cobertura. `findings.json` oferece as conclusões por evidência. `state_model.json` conserva a máquina conceitual e suas condições. `manifest.json` registra os arquivos e hashes deste recorte.
