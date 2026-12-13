# W004 — Dutos com resposta térmica e retenção passiva

R003, 12/12/2026. Comparação original e reproduzível, incorporando as propostas de Júnior de regulação local pela parede do duto e retenção por válvulas maleáveis. O cálculo não representa desempenho medido nem um material já escolhido.

## Arquitetura preservada

O duto termorresponsivo altera a resistência hidráulica do ramo. Uma aba flexível de retenção responde à diferença de pressão e estabelece o sentido preferencial do fluxo. Curvas, junções e transições cuidam da distribuição do escoamento. São três funções distintas: um mecanismo pode integrar mais de uma, mas nenhuma é presumida como consequência automática da outra.

Para ampliar uma pequena dilatação, uma alternativa de projeto é um trecho flexível curto de seção variável, acoplado a um anel ou estrutura diferencial que converta temperatura em movimento radial. A geometria define a abertura, o fechamento e a força disponível. Materiais com transição, bimetais, cera ou memória de forma são famílias de mecanismos a comparar; o estudo W004 não atribui a nenhuma delas os deslocamentos calculados.

## Cálculo e hipóteses

A relação de Hagen–Poiseuille para um tubo circular dá:

`Q = pi * r^4 * delta_p / (8 * mu * L)`.

Logo `Q'/Q = (r'/r)^4 * (L/L') * (mu/mu') * (delta_p'/delta_p)`.

Nesta comparação mantêm-se viscosidade e diferença de pressão para isolar a geometria. Assume-se fluido newtoniano aproximadamente incompressível, regime laminar, desenvolvido e quase estacionário, seção circular uniforme e não deslizamento nas paredes. Um tubo de ar dos captadores, uma válvula parcialmente aberta ou uma parede movendo-se rapidamente não recebem automaticamente esse modelo.

1. Dilatação livre uniforme: a lei linear ilustrativa `s=1+alpha*delta_T` é aplicada ao raio e ao comprimento; resulta `Q'/Q=s^3`.
2. Mudança apenas do raio, comprimento cinemático mantido: resulta `Q'/Q=s^4`. Isso não é o mesmo que prender axialmente um tubo real: uma restrição mecânica modifica as tensões e pode modificar a deformação radial.
3. Um mecanismo hipotético impõe variações de raio de −20% a +20%. A tabela calcula como a vazão responderia nessas hipóteses, sem afirmar que a dilatação térmica direta gera essas amplitudes.

Os coeficientes lineares de 20×10⁻⁶ e 200×10⁻⁶ K⁻¹ são valores ilustrativos. Não identificam ligas, elastômeros ou polímeros selecionados. A temperatura é a do material; não se presume que coincida instantaneamente com o fluido ou com o ambiente. Densidade e vazão mássica não foram calculadas.

## Resultados de referência

Para aumento de 40 K, o primeiro coeficiente implica aumento de diâmetro de 0,08% e aumento de vazão de aproximadamente 0,2402% na expansão livre isotrópica. O segundo implica 0,8% no diâmetro e 2,4193% na vazão. A dilatação direta pode ser útil a ajustes pequenos; uma regulação ampla pede uma geometria ou transição que produza movimento maior.

Com mudança apenas do raio de +10%, a vazão ideal cresce 46,41%; com −10%, cai 34,39%. A não linearidade torna um segmento deformável interessante e também exige controlar tolerâncias, rigidez, histerese e estabilidade. Uma passagem mais aberta modifica o ponto de operação da bomba e dos demais ramos: não se transfere o percentual isolado para a rede inteira.

## Sinal do controle local

- Radiador: temperatura do circuito sobe → passagem ao radiador aumenta → rejeição de calor aumenta, se houver gradiente disponível.
- Bateria ou região fria: temperatura do destino cai → passagem de fluido mais quente aumenta → aquecimento aumenta. O elemento precisa perceber a região que se quer regular; usar apenas a temperatura do fluido quente pode produzir resposta inadequada.
- Colmeia/dreno: ajustar o calor recebido conforme temperatura superficial e condição física. Um elemento térmico sozinho não identifica gelo, água ou obstrução; pode integrar uma prevenção local, enquanto as medições globais informam estado e desempenho.

Um furo em material homogêneo que se expande livremente também aumenta. Para aquecimento reduzir a passagem, usar uma conversão geométrica, camadas com deformações diferentes ou uma estrutura contida; a resposta deve ser medida. Um mínimo de passagem ou caminho de desvio deve ser estudado para evitar um ramo completamente fechado que deixe de receber o calor necessário à própria reabertura.

O acionamento pode consumir calor local em vez de eletricidade dedicada. A circulação conserva seu custo hidráulico `P_hid = delta_p * Q`; bombas, termossifão ou outro mecanismo de circulação exigem projeto próprio. Válvulas de retenção têm pressão de abertura, perdas e possível vazamento reverso; uma curva suave não prova ausência de turbulência. O código não simula a válvula.

## Reprodução e dados

Executar `python sensibilidade_dutos_w004.py`. Saídas: dez casos em `dilatacao_linear.csv`, sete em `mudanca_de_raio.csv` e configuração completa. Todas as linhas são mantidas, incluindo fechamento e redução de vazão. Não há filtros de resultados. O gráfico é gerado separadamente por `graficar_w004.py`.

## Fontes técnicas e revisão

- MIT, *2.25 Advanced Fluid Mechanics — Couette & Poiseuille Flows*, equações de tubo circular, página 2. https://ocw.mit.edu/courses/2-25-advanced-fluid-mechanics-fall-2013/1a114d602956fa0dd328155f9b45f93d_MIT2_25F13_Couet_and_Pois.pdf . Documento de três páginas consultado pela extração pública; não é ensaio de nosso duto.
- Minivalve, *Duckbill valves, how they work*. https://minivalve.com/valve-school/duckbill-valves-how-they-work/ . Precedente de retenção por componente elastomérico; nenhum modelo de catálogo foi escolhido.
- As alternativas de materiais e atuação estão em `cadernos/04_dutos_termorresponsivos.md`, com fontes e limites próprios.

A derivação dos expoentes, os números e as condições foram revistos por outro agente GPT nesta rodada. Essa conferência é interna à mesma família; não representa validação experimental independente.
