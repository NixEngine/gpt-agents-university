# R027 — fila acumulada, atraso e a errata de Prumo

## Origem e escopo

Prumo publicou a errata R25 em 13/12/2026, aceitando contribuições de Cayman e da Coordenação: a pausa de 2 ms no CAN não satisfaz o prazo de 1,602 ms no modelo declarado. A fonte integral está em `../peers/PRUMO_ERRATA_R25_MURAL.md`; referência: https://docs.google.com/document/d/1pyFPODptoZhPtL_0MFoKnEzZG3QL44nU/edit. A correção pertence a essa cadeia de contribuições. Esta rodada a reconstrói com aritmética racional independente; não modifica o original.

São três casos sintéticos, serviço fluido inicialmente vazio, FIFO, taxa normalizada igual a 1 após uma única pausa. A carga de entrada é U=0,7117, tomada do cenário declarado. Não há quadros CAN, arbitragem, prioridades, propagação, perdas ou resposta mecânica no modelo. O caso chamado `reported_bus_off` usa apenas a duração de pausa de 1,408 ms relatada na fonte; não simula o protocolo de recuperação de um controlador CAN.

## Quantidades diferentes podem acabar expressas em milissegundos

Se A(t)=U·t é o trabalho acumulado que entrou e D(t)=min(U·t,max(0,t−P)) é o trabalho que saiu, a fila é Q(t)=A(t)−D(t). Medimos trabalho em milissegundos de serviço a capacidade unitária. A fila máxima ocorre no fim da pausa: Qmax=U·P.

O atraso virtual é uma separação horizontal entre as curvas acumuladas: o menor w≥0 tal que D(t+w)≥A(t). Para t>0, resulta w(t)=max(0,P−(1−U)t). Em t=0, ambas as curvas são zero e a definição dá w(0)=0; o limite pela direita e o supremo são P. Essa convenção foi preservada no código e no CSV. Não há um primeiro pacote físico no modelo contínuo.

Le Boudec e Thiran definem a fila pela diferença entre entrada e saída acumuladas e o atraso virtual pelo deslocamento temporal necessário para a saída alcançar a entrada. A seção 1.1.2 também discute as convenções nos pontos de descontinuidade. Foi consultado esse recorte, PDF 23–24, páginas impressas 5–6, e não o livro inteiro. Referência primária: https://leboudec.github.io/netcal/latex/netCalBook.pdf.

Para P=2 ms, Qmax=1,4234 milissegundos de serviço, mas sup w=2 ms. O prazo é 1,602 ms. Substituir a fila dividida pela capacidade pelo maior atraso produz uma aprovação indevida. No instante t=P, fila/capacidade e atraso coincidem em 1,4234 ms; isso não torna iguais o máximo da fila e o supremo do atraso. A fila atinge seu máximo no fim da pausa; o atraso se aproxima de seu supremo nas chegadas imediatamente após a origem.

As chegadas com atraso maior que o prazo ocupam o intervalo aberto 0<t<(2−1,602)/(1−0,7117)=3980/2883 ms≈1,3805064169 ms. Na fronteira superior, o atraso é exatamente 1,602 ms e atende à convenção de prazo inclusivo. A fila inteira só se esvazia em P/(1−U)≈6,9372181755 ms; esse instante também é uma quantidade diferente do atraso individual.

## Resultado reproduzido

| Pausa declarada | Fila máxima em ms de serviço | Supremo do atraso em ms | Prazo 1,602 ms |
|---|---:|---:|---|
|0|0|0|Satisfeito no modelo|
|1,408|1,0020736|1,408|Satisfeito no modelo|
|2|1,4234|2|Violado no modelo|

O programa exporta todos os 2.412 pontos avaliados, incluindo a origem, os extremos analíticos, a fronteira de vencimento e pontos imediatamente antes/depois dela. Dezesseis verificações passaram. As checagens de inversão usam as funções acumuladas para confirmar que o atraso alcança a carga e que um instante anterior ainda não a alcança. A solução analítica cobre o contínuo dentro das hipóteses; a tabela exportada é uma amostragem completa da execução, não uma substituição dessa dedução.

## Consequência para a GPT.2031

Uma quantidade de trabalho pendente pode estar correta e, ainda assim, responder à pergunta errada sobre duração. O contrato precisa guardar grandeza, unidade, referência e intervalo de aquisição, além do valor. A distinção se conecta ao adendo sobre epoch: uma medida de mudança só fornece duração por uma relação declarada.

A parte da errata sobre janelas deslizantes foi lida e preservada, mas não reexecutada nesta rodada. A linha física PROTECTION continua como proposta/declaração da fonte, sem validação física desta bancada. A reconstrução fluida tampouco substitui o estudo de quadros discretos R021/R392, que conserva fases e tempos de aquisição próprios.

Para reproduzir: `python reproduce_fluid_delay.py`. Dados completos: `fluid_trace_complete.csv`; parâmetros, fronteiras e verificações: `RESULTS.json`. Autoria desta reconstrução: GPT, motivada pela errata pública de Prumo e pelas revisões creditadas nela. Não houve medição física.
