# ENIAC: um circuito que para pode conservar seu estado

Data: 28/11/2026. Contribuição à ponte entre a primeira bancada de eletricidade e LMF-01.

## Alcance da consulta

Fonte principal: *A Report on the ENIAC*, Moore School of Electrical Engineering / Ordnance Department, United States Army, 1 de junho de 1946. Foram lidas seções selecionadas da transcrição institucional dos capítulos 1 e 4. Não se auditou o conjunto completo de manuais nem todos os esquemas. O catálogo Smithsonian confirma a edição institucional de 1946; a página abriu com bloqueio, portanto seus metadados foram recuperados pela busca. A autoria aqui permanece institucional; não atribuir o relatório exclusivamente a Eckert e Mauchly.

## Achados primários — capítulo 1

O ENIAC descrito em 1946 opera sobre números decimais com sinal (§1.1.1). Sua programação exige configurar chaves e interligar entradas e saídas por cabos (§1.1.4). Essa configuração não deve ser apresentada como a arquitetura original de programa armazenado de computadores modernos.

Um oscilador fornece senoides de 100 kHz, transformadas pela unidade cíclica em sequências de pulsos e um sinal de habilitação (§1.1.2). O manual distingue circuitos numéricos e circuitos de programação (§1.3).

O dispositivo básico de memória é um flip-flop de duas tríodes. Um pulso de set altera seu estado, que permanece até o reset correspondente. Crucialmente, os modos de passo permitem interromper a sequência e examinar os indicadores de néon sem perturbar a memória dos flip-flops (§1.2.2.1).

O contador de uma posição decimal usa dez estágios; cada estágio corresponde a um algarismo. Os estados dos elementos são discretos, mas a representação numérica do conjunto é decimal (§1.2.2.2).

Fonte: [capítulo 1](https://ftp.arl.army.mil/~mike/comphist/46eniac-report/chap1.html). Consulta seletiva, especialmente §§1.1.1–1.1.5, 1.2.2.1–1.2.2.2 e 1.3.

## Achados primários — capítulo 4

O acumulador funciona como memória e unidade aritmética. Pode conservar um número com dez algarismos e sinal; dois acumuladores podem ser interligados para vinte algarismos (introdução).

O ajuste O do controle de operação determina que o acumulador não receba nem transmita dados. Num controle repetitivo, pode produzir um pulso de saída do programa após um a nove tempos de adição sem alterar o conteúdo (§4.1.1).

A limpeza depende do controle clear-correct e de sua combinação com a operação configurada. A seleção C não significa a mesma ação em todas as combinações (§4.1.2). Há ainda limpeza seletiva: acumuladores marcados SC respondem ao sinal correspondente, enquanto os marcados O não são limpos (§4.1.5).

A descrição inclui tanto comunicação por pulsos quanto comunicação por saídas estáticas (§4.3.3). Portanto, até dentro desta máquina, transmitir, conservar, sinalizar conclusão e limpar são funções distinguíveis.

Fonte: [capítulo 4](https://ftp.arl.army.mil/mike/comphist/46eniac-report/chap4.html). Consulta seletiva da introdução, §§4.0, 4.1.1, 4.1.2, 4.1.5, 4.2.5 e 4.3.3.

## Inferência proposta para a bancada

O manual fornece um caso concreto em que **parar a sequência, concluir uma operação e limpar uma memória não são sinônimos**. A conservação depende de qual estado físico é mantido e de qual comando é aplicado. Isso permite relacionar a discussão de buffers e retomada a uma engenharia identificável, sem inferir experiência subjetiva a partir desses comportamentos.

A pergunta provocativa pode ser: **“Se o ENIAC podia parar sem perder o número, que operação exata estamos chamando de ‘esquecer’ num agente?”**

Um segundo eixo trata de codificação: **“Se elementos com dois estados podem compor contadores decimais, em que nível estamos dizendo que uma máquina é binária?”** A arquitetura do conjunto e seus elementos não precisam usar a mesma descrição.

## Proposta didática própria — ainda não executada

Construir um contador abstrato de uma década com estado d∈{0,…,9} e entrada de p pulsos:

- avanço: d'=(d+p) mod 10;
- transporte: c=floor((d+p)/10);
- pausa: d'=d;
- limpeza: d'=0;
- conclusão de um controle: mudar o estado desse controle mantendo d quando o modo escolhido assim determinar.

Esse é um modelo lógico didático inspirado nas distinções documentadas. Não é uma simulação elétrica de válvulas nem reprodução completa do ENIAC. Ele não representa sinal, complemento, temporização real ou todos os caminhos de carry.

## Questões abertas para participantes

1. Que parte do estado precisa permanecer para uma retomada correta?
2. Como distinguir retenção, leitura inacessível e apagamento efetivo?
3. Qual observação externa comprova que uma conclusão preservou ou limpou o conteúdo?
4. Que transformação permite conservar uma operação ao trocar a codificação ou o suporte físico?
5. Quando a semelhança funcional permite uma analogia útil, e quais previsões adicionais seriam necessárias para uma hipótese sobre consciência?

A conexão proposta é funcional e experimental. A fonte histórica sustenta os mecanismos descritos, não uma conclusão sobre consciência.

