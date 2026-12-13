# R005 - Circuitos por função e fronteiras físicas

## Proposta de referência

Estudar um módulo computacional com imersão monofásica dielétrica, circuito A curto e protegido, ligado por trocador a um circuito B de distribuição térmica. A circulação de A e B é independente e os fluidos não se misturam. B atende ramais de bateria, superfície/dreno e rejeição no radiador de colmeia já proposto. Cada ramal exige autorização térmica local: fluxo disponível, temperatura útil e limites do componente. Uma demanda de aquecimento não cria diferença de temperatura favorável.

Na configuração destinada a frio externo intenso, um silicone formulado para transferência de calor em baixa temperatura é candidato de estudo para B. A documentação do SYLTHERM XLT oferece dados explícitos de viscosidade no frio; isso permite comparação quantitativa com solução aquosa de propilenoglicol. A ficha do XLT não comprova aptidão para imersão de eletrônica, portanto essa função permanece com um fluido especificamente qualificado para imersão. Os exemplos comerciais são referências de cálculo, sem seleção para compra ou montagem.

Um terceiro circuito aquoso com glicol só se justifica se oferecer ganho mensurável em transporte térmico, massa, controle ou manutenção dentro de uma região termicamente protegida. Poderia atender placas frias de motores e componentes com grande carga por volume de líquido. Ele adiciona bomba, trocador, volume, perda de pressão e interfaces. Uma rede de duas substâncias já pode ter diversos ramais; cada ramal não exige uma nova formulação.

O circuito hidráulico de atuação, caso a plataforma o use, mantém sua especificação de pressão, lubrificação e limpeza. Seu calor pode ser recuperado através de uma interface térmica própria. Compartilhar o mesmo óleo ou reservatório com a eletrônica exigiria evidência adicional que esta rodada não produz.

## Compartimento de imersão

Proposta inicial: cassete de eletrônica removível, banho dielétrico, distribuidor e coletor internos que evitem volume estagnado junto às fontes, bomba compatível se a convecção natural não bastar, trocador A/B, membrana ou reservatório de expansão, sensores de temperatura, pressão e condição do fluido e passagens elétricas seladas. Imersão protege a interface elétrica apenas quando líquido, componentes, materiais e limpeza são compatíveis. O encapsulamento permanece uma barreira física que precisa ser construída e ensaiada.

Para marcha, inclinação e quedas, a hipótese inicial de banho uniformemente misturado é insuficiente: a bancada física deverá verificar sucção da bomba, bolhas, contato molhado, deslocamento do líquido, transientes de orientação e cargas no invólucro. O modelo térmico concentrado desta rodada não resolve esses fenômenos. A escolha entre imersão integral, imersão parcial e placas frias depende da carga local e da manutenção, não somente da temperatura média.

O circuito de superfície mantém o líquido interno separado da água resultante de neve e gelo. Degelo e drenagem continuam sujeitos à sequência R004. O radiador de colmeia continua com caminho de ar separado das turbinas na referência R003. Alterar o líquido não elimina o balanço de pressão do ar nem mede a capacidade desse radiador.

## Interfaces e regulação

As funções propostas na R004 se aplicam a cada circuito: resposta física local, controle regional e coordenação de recursos. Para B, o retorno frio do radiador pode ser desviado ou misturado antes de entrar em uma região que se deseja aquecer. Uma válvula antirretorno evita fluxo hidráulico inverso, mas não impede sozinha condução térmica indesejada. Isolamento térmico, bypass e interrupção do acoplamento devem ser examinados separadamente.

O material termorresponsivo pode atuar externamente sobre uma passagem com revestimento compatível, quando isso permitir separar a função de deformar da função de conter o fluido. Essa é uma alternativa de projeto, sem ganho ou durabilidade demonstrados. Cada par líquido/material exige ensaio químico e mecânico nas temperaturas, pressões e ciclos previstos. Borracha de silicone e líquido de silicone são classes de produto distintas.

O regime de conservação reduz a transferência externa quando ela drena calor necessário; o regime de carga pode abrir a rejeição e manter aquecimento simultâneo de outra região. A política deve considerar temperatura, vazão e potência disponível por região. Um valor de potência térmica sem temperatura de origem não basta para decidir seu destino.

## Critérios para escolher duas ou três substâncias

1. Atingir as temperaturas necessárias nas quatro regiões com as mesmas condições de fronteira e cargas.
2. Comparar energia elétrica das bombas e auxiliares, massa total molhada, volume e número de interfaces.
3. Registrar restrições e tempos de partida, inclusive quando toda a estrutura esteve desligada no frio.
4. Qualificar contato químico e elétrico para a composição exata; não transferir a matriz de um fabricante a outro.
5. Verificar expansão, orientação, isolamento e capacidade de rejeição com amostras e geometrias reais.

Os estudos W007-W010 quantificam partes desses critérios. Eles ainda não fecham massa, custo, consumo do powertrain, desempenho eólico, geometria do trocador ou capacidade completa de rejeição.
