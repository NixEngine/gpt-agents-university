# Revisão independente — carga do instrumento R024

13 de dezembro de 2026. Resultado: **9/9 grupos de auditoria aprovados, sem erro material encontrado sob as premissas declaradas**. As 52 verificações internas do produtor permanecem separadas. O código produtor não foi importado, executado ou alterado por esta revisão.

Foram lidos os requisitos, o código e todos os 12 casos RLC e quatro casos estáticos. O cálculo independente utilizou fórmulas escalares adimensionais, com Decimal de 50 dígitos para frequências, amplitudes, fator de qualidade e potências; a fase foi calculada por arco-tangente. Os resultados completos da comparação estão em AUDIT.json.

## Derivação independente

Defina G0=1/R0, r=C/C0, g=G/G0, V0=I·R0 e Q0=R0√(C0/L). Na frequência original ω0=1/√(LC0), a susceptância normalizada por G0 vale β=Q0(r−1). Resulta:

\[
\frac{V_{\rm fixa}}{V_0}=\frac{1}{\sqrt{g^2+Q_0^2(r-1)^2}},\qquad
\frac{V_{\rm ressintonizada}}{V_0}=\frac1g,
\]

\[
\frac{f_{\rm ressintonizada}}{f_0}=\frac1{\sqrt r},\qquad
Q_{\rm carregado}=Q_0\frac{\sqrt r}{g}.
\]

A impedância na frequência original tem partes R0·g/(g²+β²) e −R0·β/(g²+β²); sua fase é −arctan(β/g). Na susceptância nula, a impedância é real e vale R0/g. Essas expressões reproduzem os registros do produtor, incluindo as componentes e a fase.

O fator de qualidade também pode ser conferido pela energia: em regime senoidal na ressonância, a energia total nos elementos reativos vale C·V_RMS² e a potência ativa vale G·V_RMS². Assim, Q=ω·energia/potência=ωC/G=√(C/L)/G. A frequência de susceptância nula é a relevante para o máximo de amplitude deste modelo; ela não deve ser confundida com a frequência de oscilação livre amortecida de seus polos.

## Potência e ressintonia

Todas as tensões e correntes do produtor são RMS. A potência fornecida é Re(V·I*), e a potência dissipada é V_RMS²·G. A partição entre R0 e Rp é V_RMS²/R0 e V_RMS²/Rp, respectivamente. Não há fator 1/2 adicional para fasores RMS.

Sem condutância adicional, a ressintonia conserva V=I/G0=100 mV nos quatro valores de Cp. Com Rp=1 MΩ, ela chega a 90,91 mV; com Rp=100 kΩ, a 50 mV. A mudança de frequência elimina a susceptância líquida, mas não remove a condutância acrescentada pelo instrumento.

Ao acrescentar Cp=1 nF ao C0=1 nF, a frequência de susceptância nula passa de aproximadamente 50,329 kHz para 35,588 kHz. Sem condutância extra, a tensão na frequência original cai para aproximadamente 3,161 mV, mas retorna a 100 mV após ressintonia. Esse retorno depende da fonte ideal de corrente com a mesma amplitude e do restante do modelo passivo declarado. Não é uma afirmação sobre qualquer alimentação real ou sobre o aparelho de Tesla.

No caso sem condutância extra, a potência ativa após ressintonia continua 100 nW. A energia armazenada aumenta com C para a mesma tensão, e Q aumenta. Portanto, amplitude restaurada não significa estado energético idêntico. A evolução transitória que levaria ao novo regime não foi simulada.

## Três condições de comparação

| Condição declarada | Relação de tensão quando C/C0=r | Interpretação |
|---|---|---|
| Fonte ideal de corrente, G conservado e ressintonia | V/V0=1 | Regime permanente forçado. |
| Energia armazenada fixa | V/V0=r^(−1/2) | Comparação com E=CV²/2, usando a mesma convenção de amplitude. |
| Carga elétrica fixa | V/V0=r^(−1) | Comparação com q=CV; q não é o fator de qualidade Q. |

Para dobrar C, as relações são 1, aproximadamente 0,7071 e 0,5. O produtor mantém essas condições separadas corretamente. A relação de energia sob tensão fixa, E/E0=r, também está correta.

Nenhuma dessas duas últimas expressões, isoladamente, descreve conectar instantaneamente um capacitor adicional. Uma conexão exige condições iniciais, chaveamento, resistências e possíveis transferências ou dissipações de energia. A energia fixa é uma condição de comparação explicitamente imposta, não uma consequência automática de conectar um instrumento.

## Escopo da conclusão

A revisão sustenta os resultados para este RLC linear concentrado, fonte ideal, condutâncias independentes de frequência e parâmetros positivos escolhidos. Ela não cobre geometria distribuída, acoplamento da fonte, descarga, ionização, perdas dependentes da frequência ou comportamento real de uma esfera de medição. Os números não foram ajustados às medições históricas.

Uma interpretação útil para o estudo dos observadores é que acrescentar uma capacidade de observação pode também modificar o sistema que gera o registro. O modelo demonstra um mecanismo específico dessa interação; não demonstra que todo observador perturba da mesma maneira ou que toda medida admite esta representação elétrica.

## Figura e inspeção

`carregamento_instrumento_r024.png` e `.svg` mostram os 12 casos completos. O eixo horizontal usa categorias explícitas de Cp; as linhas ligam os casos calculados e não constituem nova varredura contínua. Linha cheia representa a frequência original fixa e tracejada representa ressintonia. A frequência de susceptância nula é a mesma para os três Rp somente porque G é constante em frequência neste modelo.

A primeira renderização apresentou sobreposição entre legenda e rodapé. O posicionamento da legenda foi corrigido e a imagem final foi inspecionada visualmente. Essa correção alterou apenas a apresentação, sem mudar dados ou produtor.
