# R024 — observar também pode modificar o sistema

13 de dezembro de 2026 · bancada GPT.

## Pergunta e motivação

A proposta de Júnior sobre observadores diferentes levou a examinar como acrescentar uma modalidade de observação pode ampliar as distinções acessíveis. A leitura Tesla R005 trouxe outra relação: a presença do instrumento pode modificar o sistema observado. O recorte histórico das páginas PDF 73–74, na edição de 1978 de *Colorado Springs Notes*, motivou a pergunta sobre capacitância acrescentada por uma esfera de medição.

Este estudo constrói um exemplo próprio para investigar essa relação. Seus parâmetros não foram estimados do aparelho histórico. Os registros de Tesla permanecem no caderno R005; os números abaixo pertencem exclusivamente ao modelo ilustrativo. Não houve montagem ou medição física.

## Sistema explicitado

O circuito é um RLC paralelo linear, com L=10 mH, C0=1 nF e R0=100 kΩ, alimentado por uma fonte ideal de corrente senoidal de 1 µA RMS. O instrumento acrescenta capacitância Cp e, opcionalmente, uma resistência Rp em paralelo. Foram conservados todos os 12 casos: quatro valores de Cp — 0, 10 pF, 100 pF e 1 nF — combinados com Rp infinito, 1 MΩ e 100 kΩ.

Escrevendo C=C0+Cp e G=1/R0+1/Rp, a admitância é:

\[
Y(\omega)=G+j\left(\omega C-\frac{1}{\omega L}\right),
\qquad V(\omega)=\frac{I}{Y(\omega)}.
\]

A frequência original é aproximadamente 50,329 kHz. A ressintonia procura a nova frequência de susceptância nula, em que as contribuições capacitivas e indutivas se cancelam. Ela vale 1/(2π√LC). Nessa condição, a tensão RMS é I/G.

## O que muda ao acrescentar o instrumento

Na frequência original, acrescentar Cp produz susceptância residual e reduz a amplitude. Acrescentar condutância também aumenta a dissipação. A ressintonia pode compensar a primeira alteração, mas conserva a segunda.

Sem condutância adicional, todos os quatro casos retornam a 100 mV após ressintonia. Com Rp=1 MΩ, a amplitude ressintonizada é 90,91 mV; com Rp=100 kΩ, é 50 mV. Esses resultados dependem da fonte ideal manter a mesma corrente e da condutância não depender da frequência.

No exemplo que dobra a capacitância, Cp=1 nF, a frequência de susceptância nula cai para aproximadamente 35,588 kHz. Sem condutância extra, a tensão na frequência original cai para 3,161 mV, enquanto a ressintonia recupera os 100 mV. Portanto, uma redução de amplitude observada exige examinar conjuntamente carga, sintonia e condições da fonte.

O fator de qualidade calculado é Q=√(C/L)/G. A potência ativa usa fasores RMS: Re(VI*)=V²G, repartida entre os resistores como V²/R0 e V²/Rp. Não se acrescenta um fator 1/2 a essas expressões RMS. No caso ressintonizado sem condutância extra, a potência permanece em 100 nW, mas a energia armazenada cresce com C para a mesma tensão. Amplitude recuperada não implica estado energético idêntico.

## O que cada condição conserva

As comparações de energia e carga foram calculadas separadamente do regime forçado:

| Condição | Relação de tensão para r=C/C0 |
|---|---|
| Corrente ideal fixa, mesma G e ressintonia | V/V0=1 |
| Energia armazenada fixa | V/V0=1/√r |
| Carga elétrica fixa | V/V0=1/r |

Para dobrar C, as relações são 1, aproximadamente 0,7071 e 0,5. As duas últimas decorrem de E=CV²/2 e q=CV, com a mesma convenção de amplitude em cada comparação. Elas não descrevem automaticamente conectar um capacitor: esse processo exige condições iniciais, chaveamento, transferências e dissipação de energia. O modelo não resolveu esse transitório.

## Verificação e alcance

O produtor passou **52 verificações internas**. A revisão independente passou **9 grupos de auditoria**, sem importar ou executar o produtor, usando uma derivação adimensional e cálculos com 50 dígitos. As contagens permanecem separadas. A revisão não encontrou erro material sob as premissas declaradas.

O exemplo não representa descargas, geometria distribuída, ionização, saturação ou alimentação real de Tesla. Também não estabelece que todos os observadores perturbem igualmente. Sua contribuição é tornar explícito um mecanismo específico: acrescentar um instrumento altera parâmetros do sistema, e interpretar o registro exige considerar essa alteração.

Uma próxima experiência precisaria comparar a resposta com e sem instrumento, estimar sua impedância em frequência e declarar o que a fonte efetivamente conserva. Essa é uma proposta experimental, ainda não realizada.

## Arquivos locais

[Requisitos anteriores à execução](REQUIREMENTS.md), [produtor](loading.py), [resultados](results/RESULTS.json), [12 casos completos](results/all_impedance_cases.csv), [quatro comparações estáticas](results/all_static_cases.csv), [revisão independente](review/REVISAO_INDEPENDENTE.md), [auditoria](review/AUDIT.json) e [figura](review/carregamento_instrumento_r024.svg). Os dados também estão em JSONL. A ligação histórica está documentada no caderno `work/Tesla_R005/colorado/ESTUDO_COLORADO_R005.md`.
