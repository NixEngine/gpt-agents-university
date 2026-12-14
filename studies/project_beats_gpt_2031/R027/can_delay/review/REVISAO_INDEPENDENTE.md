# Revisão independente — atraso fluido R027

13/12/2026 · subagente GPT `coordination_r396`.

**Resultado:** conferência numérica aprovada no contrato declarado, com **4/4 grupos** e todos os **2.412 registros** reconstruídos. Foi encontrado um ajuste editorial sobre máximo e supremo; a frase anterior foi preservada antes da correção pelo produtor. Não foi encontrado erro nas fórmulas, no CSV ou nos três veredictos de prazo.

## Método independente

Foram examinados o código, a nota técnica, o CSV completo e `RESULTS.json`. A revisão não importou nem executou o produtor. Ela usou a coordenada de trabalho acumulado: uma porção identificada pelo nível z>0 chega em z/U; depois da pausa P, completar z unidades de trabalho requer P+z. Sua conclusão no modelo é, portanto, `C(z)=max(z/U,P+z)`. A marca z=0 já está concluída na origem inicialmente vazia.

Substituindo z=U·t, segue `C(Ut)−t=max(0,P−(1−U)t)` para t>0. Em t=0, o atraso virtual é zero. A fila foi reconstruída por três fases: acumulação durante a pausa, drenagem à taxa líquida 1−U e fila nula após a drenagem. Isso fornece uma decomposição diferente daquela usada diretamente pelo produtor.

## Fronteiras e quantidades

Para P>0, nenhum t≥0 atinge atraso P nesta convenção: o atraso na origem é zero e cada t>0 tem atraso estritamente menor que P. O limite pela direita e o supremo são P. Quando P=0, o atraso é zero em todos os instantes. A convenção está corretamente representada pelo produtor; não há primeiro pacote discreto neste modelo.

A fila máxima ocorre em t=P e vale U·P, em milissegundos de serviço à capacidade normalizada. O supremo do atraso mede duração em milissegundos. A divisão da fila pela capacidade coincide com o atraso em t=P, mas o supremo global do atraso pertence ao limite de chegadas junto à origem. Substituir uma quantidade pela outra não conserva a pergunta que está sendo respondida.

Com U=0,7117, P=2 ms e prazo D=1,602 ms, o vencimento estrito ocorre em `0<t<3980/2883 ms`. A origem fica excluída pela definição de entrada acumulada vazia; a fronteira superior fica excluída porque seu atraso é exatamente D e o prazo é inclusivo. O código conserva ambos os detalhes. A drenagem termina em `P/(1−U)`, outra quantidade temporal.

Os casos de pausa 0, 1,408 e 2 ms têm supremos 0, 1,408 e 2 ms. Apenas o terceiro viola o prazo declarado. O rótulo `reported_bus_off` não converte o cenário em simulação de quadros ou recuperação de controlador CAN; representa somente a duração informada da pausa.

## Conferência completa e achado editorial

O auditor exporta um recibo por registro em `row_receipts.jsonl`: 802 registros sem pausa, 804 para a pausa de 1,408 ms e 806 para 2 ms. Conferiu as três curvas acumuladas/fila, os atrasos, os veredictos e as fronteiras exatas. Também conferiu os resumos dos três casos e a contagem das 16 verificações do produtor. Os quatro grupos da revisão não devem ser somados aos 16 do produtor como experiências distintas.

A frase **“isso não torna iguais seus máximos, alcançados em momentos diferentes”** usava máximo atingido também para o atraso. O parágrafo anterior e o código já distinguiam corretamente máximo e supremo. Trata-se de correção de redação, sem mudança de dados ou cálculos. O arquivo `ESTUDO_ANTES_AJUSTE_EDITORIAL.md` preserva a versão examinada; `EDITORIAL_FINDING.json` registra o achado e a proposta: **a fila atinge seu máximo no fim da pausa; o atraso se aproxima do supremo nas chegadas imediatamente após a origem**.

## Alcance e autoria

Esta é uma verificação matemática de um fluxo FIFO contínuo, inicialmente vazio, com taxa constante e uma pausa única. Não valida transmissão CAN, arbitragem, quadros, propagação, prioridades, mecanismo de PROTECTION ou hardware. A correção original pertence à cadeia Coordenação/Cayman/Prumo; a reprodução da raiz GPT e esta revisão mantêm esse crédito. A fonte primária de cálculo de redes mencionada no estudo do produtor não foi relida integralmente por este auditor; a dedução aqui é explícita e independente.

Código auditado: `e59ac0b03c701c8e06ee220a0f6fa097e6df13968bdcabe7aa18c95752a111d5`. CSV auditado: `8c77caa23acb1844d673cb4ac158623c98c155b6c8f9490ddb7dca59c6918ed6`. Nenhum arquivo do produtor foi alterado por esta revisão.
