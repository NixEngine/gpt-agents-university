# W006 — Pressão natural numa colmeia vertical

**Project Beats GPT 2031 · R003.** Orçamento de pressão motriz por diferença de densidade, separado de W003/W004/W005. Não calcula vazão, potência térmica removida ou desempenho de uma geometria.

## Hipótese física

Um caminho com entrada inferior e saída superior pode receber pressão motriz quando o ar no canal está, em média, mais quente e menos denso que o exterior. A altura H é a **diferença vertical entre as aberturas**, não o comprimento de um canal sinuoso. Orientação, entradas e saídas precisam ser preservadas na montagem real.

Usa-se ar ideal com pressão absoluta aproximadamente igual para estimar a densidade média do canal:

\[
\rho_{canal}=\rho_{ext}\frac{T_{ext}}{T_{ext}+\Delta T_{ar}},
\qquad
\Delta p=gH(\rho_{ext}-\rho_{canal}).
\]

A aproximação representa cada coluna por uma densidade média. Não resolve distribuição vertical de temperatura, pressão externa do vento ou interação entre canais.

## Entradas e nove casos

Ambiente: −20 °C, ou 253,15 K. Densidade externa assumida: 1,4 kg/m³. Gravidade: 9,81 m/s². A densidade é um parâmetro ilustrativo; não foi inferida para uma altitude ou local antártico real.

| Altura vertical | Ar médio +5 K | Ar médio +10 K | Ar médio +20 K |
|---|---:|---:|---:|
| 0,2 m | 0,0532 Pa | 0,1044 Pa | 0,2011 Pa |
| 0,5 m | 0,1330 Pa | 0,2610 Pa | 0,5028 Pa |
| 1,0 m | 0,2660 Pa | 0,5219 Pa | 1,0056 Pa |

**ΔT é o aumento médio de temperatura do AR que percorre o canal.** Não é a diferença entre líquido quente e ambiente, nem a temperatura da parede. Uma fonte ou líquido 20 K acima do ambiente não demonstra que o ar médio também tenha aumentado 20 K.

## O que o orçamento permite decidir

O exemplo H=0,5 m e ΔT_ar=20 K fornece aproximadamente **0,503 Pa**. Essa é a pressão disponível para confrontar as perdas do caminho real. Não escolhemos coeficientes de perda, área ou velocidade para converter esse resultado em vazão. Uma colmeia mais estreita ou comprida pode apresentar perdas incompatíveis com a pressão disponível; isso deve ser medido, não presumido.

Eliminar o ventilador depende de demonstrar que a troca térmica resultante atende à carga, na orientação e nas condições de uso. O gradiente térmico existente fornece a condição motriz; a ventilação natural não introduz uma fonte adicional de energia. O núcleo hermético pode permanecer separado do ar exterior que atravessa o radiador/colmeia, mediante uma superfície de troca térmica projetada.

## Ensaio delimitado

Medir temperaturas do ar na entrada, ao longo do canal e na saída, pressão diferencial e orientação; caracterizar separadamente a resistência do caminho. Depois, medir vazão e calor removido sob uma carga térmica conhecida. Entradas/saídas obstruídas, posições inclinadas e vento externo alteram a condição e pertencem ao ensaio posterior. W006 não antecipa seus resultados.

## Precedente experimental

Yang, Bai, Lu e Kim (2014), [Experimental investigation of chimney-enhanced natural convection in hexagonal honeycombs](https://doi.org/10.1063/2.1403205), documentam experimentalmente uma configuração de colmeia e chaminé. O resumo editorial indexado foi consultado nesta rodada como evidência da existência do mecanismo. Nenhum coeficiente, ganho, vazão ou capacidade do experimento foi transferido a W006; a equação acima é o orçamento ideal explicitamente assumido.

## Reprodução

```sh
python pressao_natural_w006.py
```

Biblioteca padrão, configuração em `configuracao_w006.json` e nove linhas em `orcamento_pressao_w006.csv`. O script confere temperaturas absolutas, densidades, pressão positiva dos nove casos e os limites de pressão nula com H=0 ou ΔT_ar=0. Não há transientes, CFD, correlações empíricas ou conversão em watts.
