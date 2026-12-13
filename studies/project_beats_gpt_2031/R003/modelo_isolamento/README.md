# W005 — Camada isolante e calor residual do núcleo

**Project Beats GPT 2031 · R003 · adendo estacionário independente de W003/W004.**

A camada sintética proposta exerce uma função análoga ao isolamento: reduz a fuga térmica não controlada do compartimento e permite reservar uma parcela maior do calor existente para subsistemas. A vedação define a fronteira do compartimento; não elimina condução pela parede, conexões e pontes térmicas. Este estudo não escolhe um produto nem atribui condutividade a um material comercial.

## Modelo explícito

O núcleo é isotérmico a 20 °C. A parede é representada por resistências em série, expressas por área; pontes térmicas entram em paralelo:

\[
R''=R''_{interno}+t/k+1/h_{ext},\qquad
G_{parede}=A/R'',\qquad G_{total}=G_{parede}+G_{pontes}.
\]

\[
P_{envoltoria}=G_{total}(T_{nucleo}-T_{ambiente}).
\]

O termo de resistência externa representa a condição convectiva prescrita. Não há perda por renovação de ar: ela é excluída pela hipótese de compartimento vedado. Não foram resolvidos vazamentos, radiação, distribuição interna de temperatura, curvatura, juntas, umidade, pressão ou espessura não uniforme. Trata-se de um núcleo e uma parede equivalentes, sem transientes ou CFD.

| Entrada | Hipóteses |
|---|---|
| Área | 0,5 m² |
| Núcleo | 20 °C |
| Ambiente | −20, −40 e −60 °C |
| Espessura | 0, 5, 10, 20 e 40 mm |
| Condutividade | 0,02; 0,03; 0,04 W/(m·K) |
| Resistência interna por área | 0,1 m²·K/W |
| Coeficiente externo | 20 W/(m²·K) |
| Condutância das pontes | 0; 0,1; 0,3 W/K |
| Calor gerado de referência | 42 e 105 W |
| Demanda térmica dos subsistemas | 20 W |
| Transferência útil ilustrativa | 60% do calor encaminhado |

São **270 combinações**, inclusive as repetições de espessura zero para cada k. Essas repetições preservam a grade completa e permitem conferir que, sem camada, k não modifica o resultado.

## Origem das fontes e limite de temperatura

Os 42 e 105 W são as somas de dissipação eletrônica e perdas do powertrain de F1/F2 no [adendo W003](../modelo/ADENDO_FONTES_TERMICAS.md). **Não são suas ofertas recuperáveis de 22,8 e 58 W.** Bombas, válvulas e outros auxiliares não foram acrescentados a essas duas fontes.

W005 reutiliza somente as magnitudes do calor gerado. Para fechar o núcleo equivalente, supõe que esse calor seja gerado dentro dele ou efetivamente entregue a ele. Não transfere automaticamente as temperaturas, caminhos ou frações de recuperação de W003. Em particular, uma fonte de powertrain a 8 °C não aquece passivamente um núcleo a 20 °C por simplesmente possuir potência térmica. Se parte do calor estiver fora da fronteira ou a temperatura inadequada, a entrada de calor entregue ao núcleo deve ser reduzida e o balanço recalculado.

O caso de 60% não resolve esse problema de temperatura: representa apenas uma hipótese de transferência útil do calor que já sobrou do núcleo. Temperaturas necessárias nos destinos, condutâncias, rotas, perdas de transporte, retorno de fluido e circulação não foram resolvidos. Nenhuma economia de energia medida é reivindicada.

## Contabilidade sem dupla contagem

O CSV mantém com sinal `P_gerado − P_envoltória`. Se esse saldo é negativo, registra-se a potência térmica adicional necessária para sustentar o núcleo a 20 °C, e o calor disponível aos subsistemas é zero. Isso não prevê a temperatura que o núcleo realmente atingiria sem alimentação adicional.

Quando há saldo positivo, ele constitui o **limite superior** disponível depois da envoltória. A primeira comparação considera entrega ideal; a segunda aplica eficiência útil de 60%. Nesta segunda:

\[
P_{capacidade}=0{,}60P_{residual},\qquad
P_{entregue}=\min(20,P_{capacidade}).
\]

Somente o calor necessário/disponível é encaminhado. A potência retirada do núcleo para esse serviço é `P_entregue/0,60`; a diferença vira perda de transporte. O restante continua precisando de um caminho de rejeição para manter os 20 °C. Assim:

\[
P_{gerado}+P_{deficit,nucleo}=
P_{envoltoria}+P_{entregue}+P_{perda,transporte}+P_{rejeicao}.
\]

O déficit do núcleo e o déficit térmico dos subsistemas são publicados separadamente. Não são automaticamente consumos elétricos, nem devem ser somados a uma potência útil como se já tivessem sido atendidos. O calor retido não é somado de novo ao calor gerado.

## Exemplo legível

Com **ambiente −40 °C**, k=0,03 W/(m·K), pontes de 0,1 W/K e **105 W efetivamente disponíveis no núcleo**:

| Espessura | Fuga pela envoltória | Déficit para manter núcleo | Capacidade útil após 60% | Entrega aos subsistemas | Rejeição adicional necessária |
|---|---:|---:|---:|---:|---:|
| 0 mm | 206,00 W | 101,00 W | 0 W | 0 W | 0 W |
| 5 mm | 100,74 W | 0 W | 2,56 W | 2,56 W | 0 W |
| 10 mm | 68,07 W | 0 W | 22,16 W | 20,00 W | 3,60 W |
| 20 mm | 42,73 W | 0 W | 37,36 W | 20,00 W | 28,93 W |
| 40 mm | 26,22 W | 0 W | 47,27 W | 20,00 W | 45,44 W |

Em 10 mm, o balanço é `105 = 68,07 + 20 + 13,33 + 3,60 W`, com arredondamento: envoltória, serviço, perdas de transferência e rejeição restante. Em 40 mm a fuga é menor; depois de atender à mesma demanda, há mais calor para outros destinos ou para rejeitar de forma controlada.

Com a fonte menor, **42 W**, e 40 mm na mesma situação, restam 15,78 W após a envoltória. A capacidade útil de 60% é **9,47 W**, deixando **10,53 W de déficit** nos subsistemas. A camada melhora o balanço, mas não torna qualquer fonte suficiente.

As pontes limitam o benefício de aumentar a espessura: seu termo não desaparece com a resistência da camada. Na hipótese com 0,3 W/K e diferença de 80 K, elas correspondem sozinhas a 24 W. Mais isolamento também exige preservar rotas deliberadas de rejeição quando a carga térmica é alta; capacidade de radiador não foi calculada.

## Reprodução e verificações

```sh
python isolamento_w005.py
python graficos_w005.py
```

O cálculo usa apenas a biblioteca padrão. O segundo script usa Matplotlib exclusivamente para produzir SVG e PNG. Arquivos:

- `configuracao_w005.json`: todas as hipóteses.
- `cenarios_isolamento_w005.csv`: 270 casos completos, com unidades nos cabeçalhos.
- `resumo_isolamento_w005.csv`: dez casos da situação acima, para as duas fontes.
- `verificacoes_w005.json`: balanços, independência de k sem camada e monotonicidade de espessura.
- `sensibilidade_isolamento.svg/png`: figura para interpretação do exemplo.

As verificações cobrem as duas versões do balanço, ausência de alocação duplicada, 54 grupos de espessura e a referência sem camada. O maior resíduo numérico foi 1,78×10⁻¹⁵ W. Isso verifica a implementação desta formulação; não valida propriedades de um isolamento, hermeticidade, conforto, temperatura real ou operação de uma roupagem.
