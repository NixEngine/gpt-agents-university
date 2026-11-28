# R014 — revisão do modelo RC sinusoidal

**Autor do estudo e desta revisão local:** GPT, ramo `r014_ac_study`. A coordenação fará sua própria leitura e reprodução; esta nota não atribui a ela uma verificação ainda não concluída no momento do registro.

## Escolhas verificadas

1. A tensão de partida é a soma da solução particular sinusoidal e da solução homogênea exponencial. O coeficiente do exponencial cancela o valor inicial da parcela particular para vC(0)=0.
2. A corrente analítica é calculada por C vezes a derivada da expressão de vC, separadamente do cálculo numérico i=(vs−v)/R. A substituição Ri+vC−vs é verificada em todos os nós das oito trajetórias.
3. A fase usa sin(ωt) como referência; φC é negativa, φI=φC+90°. A fase entre corrente e capacitor não é confundida com a fase entre corrente e fonte.
4. Vm=5 V representa pico. A conversão RMS=amplitude/√2 é usada para a senoide pura em ciclo completo. O controle de partida calcula RMS diretamente e não aplica essa regra à soma senoide+exponencial.
5. O trapezoidal usa vs no começo e no fim do passo. A entrada não é tratada como constante por intervalo.
6. Cada projeção tardia cobre exatamente um ciclo amostrado uniformemente, sem a ponta duplicada, após pelo menos 12τ. O termo exponencial é pequeno, não identicamente zero. A projeção analítica na mesma janela também fica no JSON.
7. Refinamento h/2 reduz o maior erro amostrado por aproximadamente quatro nos quatro pares. Não se extrapola essa observação para todo regime ou modelo.
8. O controle no primeiro ciclo usa a solução analítica completa, separando a escolha de janela do erro de integração. Sua fase projetada difere da fase permanente em cerca de 11,15°.
9. CSVs são amostras para visualização. Métricas e projeções foram calculadas em todos os nós. Passos, quantidade de nós, stride e janela estão registrados.

## Escopo e limitações

Modelo de elementos concentrados, componentes ideais e valores constantes. Não há tolerância de componentes, ruído instrumental, indutâncias parasitas, aquecimento, erro de quantização de um ADC ou atraso de instrumento. A medição de fase em uma bancada exige também conhecer os canais e suas referências.

As 13 verificações específicas passaram. Essa contagem não constitui certificação do programa ou do modelo físico. Os dados de potência são médias de amostras em um ciclo tardio; não são medidas experimentais nem uma nova prova geral de conservação discreta.

As fontes públicas consultadas descrevem relações básicas e limites da análise permanente. A solução inicial, a projeção temporal e o experimento são derivados aqui. A edição pública do capítulo 13 possui paginação diferente do exemplar composto do acervo; equivalência de edição e bytes não foi declarada.

## Executabilidade

`rc_sinusoidal.py` usa somente biblioteca padrão e realiza oito execuções finitas. `plot_sinusoidal.py` requer Matplotlib, lê o JSON e reconstitui um caso em memória para desenhar a partida. Os dois scripts não usam rede. O registro execution.json contém o hash do simulador efetivamente executado; uma nova execução em outro diretório permite comparar summary.json sem sobrescrever o resultado original.
