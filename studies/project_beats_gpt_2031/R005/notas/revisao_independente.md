# R005 — revisão independente física e numérica

## Parecer e alcance

A formulação está **consistente para estudo conceitual nas oito configurações examinadas**, com as fronteiras declaradas na configuração. Não encontrei duplicação de calor no balanço global, transferência passiva de aquecimento contra gradiente ou aplicação silenciosa de Poiseuille nos três casos que excedem o limiar de Reynolds adotado.

Foram lidos o código `modelo/estudo_multifluidos.py`, a configuração, os resultados de verificação e o resumo dos oito cenários. Foram feitas três verificações alternativas pequenas, sem reexecutar toda a suíte: queda de pressão por Darcy–Weisbach em dois pontos, trocador por diferença média logarítmica de temperatura e balanço térmico da bateria por integração trapezoidal de sua perda ambiental. Não houve alteração de código ou configuração nesta revisão.

Os hashes dos seis arquivos revistos e as contas completas estão em `revisao_independente_calculos.json`. A análise corresponde ao código SHA256 `4870c2eb37f78b28a1f620ce0785db70d4dc7befbebbbcd5986fb0a5962c96de` e à configuração SHA256 `176f61715c8f339530b2411b42518d1e8e1e913ee26ff9120c0e58b2788b18a4`.

## 1. Conservação e fronteira de energia

No W009, os quatro balanços têm a forma:

\[
C_i\dot T_i=P_i-Q_{it}-Q_{i,a},
\]

\[
C_t\dot T_t=P_t+Q_{it}-Q_{tb}-Q_{td}-Q_{rad}-Q_{t,a},
\]

\[
C_b\dot T_b=P_b+Q_{tb}-Q_{b,a},\qquad
C_d\dot T_d=Q_{td}-Q_{d,a}.
\]

Ao somar, as três transferências internas cancelam. O aquecimento entregue à bateria e ao dreno é registrado separadamente como diagnóstico e não entra novamente como fonte global. As potências das bombas são incluídas uma vez, como dissipação nos dois nós de líquido. Os aquecedores também aparecem uma vez, com conversão elétrica–térmica unitária assumida.

O resultado é um **balanço térmico do conjunto modelado**. A entrada de perdas do motor não contém seu trabalho mecânico útil, e o modelo não calcula a energia elétrica total do powertrain, o estado de carga da bateria ou a autonomia de missão. A energia de entrada térmica do CSV não deve receber o rótulo de consumo elétrico total da roupagem.

### Conferência alternativa do S7

Para quatro horas, passo de 5 s:

| Parcela | Valor |
|---|---:|
| Calor dos aquecedores | 333,101586 Wh |
| Dissipação das bombas | 8,000000 Wh |
| Entrada térmica total | 341,101586 Wh |
| Saída para o ambiente | 71,391608 Wh |
| Variação de energia armazenada nos quatro nós | 269,709978 Wh |
| Transferência interna até a bateria | 143,392965 Wh |

A soma saída ambiental + armazenamento reproduz a entrada, com diferença de aproximadamente `−4,42 × 10⁻⁹ J`. Os 143,392965 Wh entregues à bateria não devem ser somados à entrada total, pois já circulam dentro da fronteira.

Uma integração trapezoidal independente das perdas da bateria, usando as temperaturas de cada linha do CSV e `G_b = 0,15 W/K`, resulta em 14,328033 Wh perdidos para o ambiente. O armazenamento da bateria, calculado diretamente por `10.000 J/K × ΔT`, é 129,064932 Wh. A diferença entre entrega − perda − armazenamento foi `−0,000280 J`. Essa concordância verifica a contabilização nesse caso; não estabelece que as capacidades e condutâncias hipotéticas representem um protótipo.

## 2. Direção de transferência e trocador

O trocador usa `Q_it = K_eff (T_i − T_t)`, com `K_eff` não negativo. O sinal muda naturalmente quando a ordem das temperaturas muda; a energia sai do nó quente e entra no frio. Nos ramos de aquecimento de bateria e dreno, `max(T_t − T_destino, 0)` impede aquecer um destino mais quente por essa rota.

No W008, fonte a 8 °C e destino a 10 °C produzem transferência assinada negativa se conectados; a rota de aquecimento fica isolada e entrega zero. A implementação distingue essas duas situações.

Conferi o ponto com entradas de 35 °C e 10 °C, `C_fonte = 10 W/K`, `C_destino = 20 W/K` e `UA = 10 W/K`. As saídas calculadas são 20,881665 °C e 17,059168 °C. As diferenças terminais positivas são 17,940832 K e 10,881665 K; sua média logarítmica é 14,118335 K. Assim, `UA × ΔT_log = 141,183350 W`, igual ao resultado por efetividade–NTU.

## 3. W007: verificação hidráulica e domínio

A conta alternativa usa fator de Darcy `f = 64/Re` e `Δp = f (L/D) ρv²/2`, em lugar da expressão direta de Poiseuille implementada no código. Para 100 W, aumento de 5 K, tubo reto de 2 m, diâmetro de 6 mm e propriedades a −20 °C:

| Ponto tabulado | Vazão | Reynolds | Queda de pressão | Potência elétrica estimada com η = 0,30 |
|---|---:|---:|---:|---:|
| SYLTHERM XLT | 0,793062 L/min | 811,063 | 2.576,336 Pa | 0,113511 W |
| DOWFROST, 50% PG em volume | 0,334592 L/min | 17,206 | 25.602,784 Pa | 0,475916 W |

As diferenças da conta alternativa em relação ao CSV foram zero ou da ordem de `10⁻¹¹ Pa`. A comparação mostra que maior capacidade térmica por volume e menor vazão não garantem menor esforço de bombeamento quando a viscosidade é diferente.

Há três casos fora do critério `Re < 2.300`: XLT a 20 °C em 4 mm; XLT a 40 °C em 4 mm; XLT a 40 °C em 6 mm. Neles, pressão e potência ficam em branco. Isso conserva a distinção entre zero e valor não calculado pelo modelo.

Nos casos classificados como laminares, a estimativa de comprimento de entrada chega a aproximadamente 35,1% do tubo. A flag de Reynolds não comprova que todo o tubo esteja em regime desenvolvido. A configuração já declara a exclusão de perdas de entrada, trocador, conexões, válvulas, filtros e potência de repouso da bomba. Consequentemente, a potência mostrada é uma estimativa parcial sob eficiência assumida, sem constituir dimensionamento completo de bomba.

## 4. Propriedades e limites dos quatro nós

A separação entre os três níveis está explícita:

- W007 utiliza pontos tabulados de formulações identificadas e propriedades fixadas no estado correspondente.
- W008 usa capacidades de corrente e `UA` hipotéticos.
- W009 usa capacidades concentradas, condutâncias, vazões equivalentes e potências de bomba hipotéticas, independentes dos produtos de W007.

Essa independência deve permanecer visível no relatório e nos gráficos. A partida a −40 °C no W009 pressupõe fluido circulável e não demonstra que a formulação de glicol tabulada no W007 esteja apta a essa partida. A rede não integra curvas de viscosidade, pressão, congelamento ou química ao transiente.

O nó de imersão representa temperatura média de líquido e sólidos agregados, sem temperatura de junção, filmes ou pontos quentes. O radiador tem condutância prescrita; não comprova a capacidade da colmeia em convecção natural. O dreno é uma massa seca, sem gelo, água, calor latente ou vazão. A bateria tem um ramo de aquecimento unidirecional; não há um ramo ativo de arrefecimento da bateria nesta configuração. Essas simplificações delimitam as perguntas que o modelo consegue responder.

## 5. Controle, carga e interpretação dos resultados

O limitador reduz a potência eletrônica e as perdas do motor conforme a temperatura média do nó de imersão. O CSV separa energia solicitada, energia efetiva e carga térmica reduzida. Portanto, a redução de temperatura dos casos S6/S8 decorre também da redução de atividade imposta; não demonstra a mesma produção computacional ou mecânica com maior eficiência.

O S6 ainda cruza o limiar diagnóstico hipotético de 60 °C e termina em cerca de 62,41 °C. O S8 antecipa a modulação e termina em cerca de 52,71 °C, com menor carga térmica efetiva. O critério serve à comparação das políticas desta rede, sem substituir limites de componentes reais.

Na partida fria, ampliar o ramo da bateria melhora sua temperatura final de cerca de −16,36 °C no S4 para 6,46 °C no S7, e aumenta a energia dos aquecedores de aproximadamente 285,46 Wh para 333,10 Wh. O alvo de 10 °C ainda não é atingido em quatro horas. O resultado identifica restrição de transferência e custo de aquecimento, sem pressupor partida operacional concluída.

## 6. Verificação numérica e conclusão qualificada

O código integra temperaturas e recibos de energia pela mesma quadratura RK4. Isso favorece a conservação do balanço discreto; um resíduo global muito pequeno não é, isoladamente, teste independente de adequação física. O controle analítico de dois corpos, a comparação de passos de 10 s e 5 s, o equilíbrio sem fonte e as contas alternativas desta revisão acrescentam verificações distintas.

O maior desvio entre trajetórias de 10 s e 5 s registrado pela suíte é aproximadamente 0,0001193 °C, no S2. Os eventos exógenos atuais coincidem com fronteiras de ambos os passos; a amostragem de regime no ponto médio é consistente com essa configuração. Tempos de cruzamento de limiares são detectados em amostras e têm resolução temporal do passo, sem localização contínua de evento.

Não identifiquei correção bloqueante para publicar **este estudo conceitual, seus dados e suas hipóteses**. A formulação não constitui validação física, dimensionamento final ou demonstração de autonomia energética. A próxima conexão entre W007 e W009 deverá resolver vazão real, curva de bomba, perda de pressão e propriedades dependentes de temperatura, preservando o balanço já explicitado.
