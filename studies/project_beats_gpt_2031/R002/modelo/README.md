# W001 — Módulos e arranjos de captação eólica

**Project Beats GPT 2031 · Bancada GPT.2031 · Rodada R002 · Versão 0.1**

Este é um modelo preliminar reproduzível para comparar tamanhos e quantidades de módulos. Todos os coeficientes aerodinâmicos, rendimentos e orçamentos auxiliares são hipóteses de estudo. A geometria externa especifica envelopes de acomodação; não define um rotor fabricável nem uma curva de produto. Não foram executados CFD, ensaio em túnel, medição de uma turbina ou validação polar.

## 1. Resultado e como usá-lo

Foram calculados **21.060 cenários estacionários**, preservados em `varredura_completa.csv`, e **160 casos adicionais de movimento relativo**, em `movimento_relativo.csv`. A configuração explicita os cinco tamanhos M80/M120/M180/M240/M360 e oito arranjos. Cinco módulos isolados também fazem parte da varredura.

O resumo `RESUMO.md` e os arquivos `resumo_referencia.csv/json` contêm os 24 casos de referência dos oito arranjos a 6, 10 e 15 m/s. No cenário base, H6 — dois M180 e quatro M80 — calcula **0,328 / 3,259 / 12,139 W líquidos** nessas três velocidades incidentes. H9 — um M360 e oito M80 — calcula **0,975 / 6,838 / 24,598 W líquidos**. São resultados condicionais ao modelo.

Os coeficientes são iguais entre tamanhos para isolar inicialmente geometria, contagem e consumo auxiliar. Assim, as diferenças calculadas **não demonstram eficiência aerodinâmica superior de um tamanho**. A influência de Reynolds, folgas, perfil, solidez, gerador e controle precisa de caracterização própria.

## 2. Módulos e áreas

| Módulo | Rotor (mm) | Diâmetro externo (mm) | Profundidade reservada (mm) | Orçamento auxiliar individual (W) |
|---|---:|---:|---:|---:|
| M80 | 80 | 110 | 65 | 0,03 |
| M120 | 120 | 160 | 85 | 0,05 |
| M180 | 180 | 230 | 115 | 0,08 |
| M240 | 240 | 300 | 145 | 0,12 |
| M360 | 360 | 440 | 185 | 0,20 |

Diâmetros e profundidades são envelopes de projeto aprovados para esta rodada. A massa permanece desconhecida (`null` no JSON). Além dos módulos, cada arranjo reserva **0,20 W** para supervisão. Esse orçamento não inclui a computação geral, os motores ou outros consumidores da roupagem. Ele é subtraído também quando a geração está suspensa; os valores líquidos negativos são preservados.

Para cada módulo, a área de rotor é:

\[
A=\pi D^2/4.
\]

A soma das áreas externas usa o diâmetro de carenagem. Ela representa discos geométricos sem sobreposição, **não a área total da roupagem, a área de coleta distante nem o retângulo necessário para acomodar os módulos**. A diferença entre disco externo e rotor fornece a área anular frontal usada na referência de arrasto. Não foi atribuído ganho de concentração ao duto.

Arranjos: T1_240=1×M240; T2_180=2×M180; T4_120=4×M120; T9_80=9×M80; T1_360=1×M360; H6=2×M180+4×M80; D6=2×M180+4×M120; H9=1×M360+8×M80. O prefixo é apenas identificador. A solução da distribuição sobre o corpo pertence ao desenho mecânico; nesta referência todas as entradas têm a mesma normal, estão expostas à frente e não se sobrepõem.

**Comparação de área igual:** 1×240 mm, 4×120 mm e 9×80 mm têm exatamente a mesma área total de rotor: cerca de 0,04524 m². Sob Cp, velocidade e rendimento iguais, fornecem a mesma potência bruta. O modelo diferencia suas reservas auxiliares e áreas externas. Em um protótipo, seus desempenhos aerodinâmicos e elétricos também poderão diferir; tais diferenças não foram inventadas aqui.

## 3. Vento relativo, orientação e exposição

O sistema de coordenadas define +x como o sentido do escoamento frontal de referência. A normal considerada na captação é +x. A velocidade relativa é:

\[
\mathbf v_r=\mathbf v_{vento}-\mathbf v_{corpo}.
\]

A velocidade normal usada no balanço é:

\[
v_n=k\max(0,\mathbf v_r\cdot\mathbf n).
\]

O fator hipotético de velocidade local `k` assume 0,65; 0,85; 1,0. O caso base usa **0,85**, aplicado uma única vez à velocidade. A potência sofre então o fator cúbico correspondente: 0,85³≈0,614. Não há uma segunda penalidade por interferência aplicada depois. `k` reúne de forma agregada incertezas de exposição e bloqueio; não resulta de CFD, nem representa todas as interações reais entre corpo, vento e dutos. Todos os módulos recebem o mesmo valor no cenário. O modelo exclui amplificação local (`k>1`).

Para o corpo parado, a projeção normal implica dependência aproximada cos³ do ângulo na potência. Isso é uma simplificação geométrica escolhida para análise de sensibilidade, **não uma lei universal de turbinas em desalinhamento**. A carga lateral, a separação de escoamento, os efeitos da carenagem e os casos reais de yaw precisam de tratamento próprio. O experimento de Nanos et al. [4] mostra a necessidade de caracterizar a máquina específica; não fornece uma curva pronta para estes módulos.

As densidades de 0,95, 1,225 e 1,40 kg/m³ são cenários. O valor base 1,225 não constitui caracterização atmosférica da Antártida. Velocidades e direção também são entradas hipotéticas, sem série meteorológica observada. A média temporal de potência não pode ser inferida elevando simplesmente uma velocidade média ao cubo.

## 4. Potência e controle hipotético

\[
P_{fluxo}=\tfrac12\rho A v_n^3,
\quad P_{m,pot}=C_p P_{fluxo},
\quad P_{e,pot}=\eta P_{m,pot}.
\]

São três cenários conjuntos de desempenho, sem probabilidades associadas:

| Cenário | Cp assumido | Rendimento eletromecânico assumido |
|---|---:|---:|
| Baixo | 0,10 | 0,60 |
| Base | 0,20 | 0,70 |
| Alto | 0,30 | 0,80 |

`η` agrega as perdas entre potência mecânica extraída e barramento elétrico: gerador, retificação e conversão, na simplificação adotada. Não resolve rendimento por carga, atrito de partida, tensão mínima ou carregamento eletroquímico. Os três pares são hipóteses, não intervalos estatísticos ou valores calibrados em outro rotor.

**Entrada e corte.** A disponibilidade da geração é permitida no intervalo **3≤|v_r|<25 m/s**, se houver componente normal positiva. Os limiares se referem à velocidade relativa incidente, antes de `k` e da projeção. São parâmetros de controle provisórios. Não demonstram partida de uma máquina real a 3 m/s, operação certificada até 25 m/s ou sobrevivência acima disso.

**Teto elétrico.** Cada módulo recebe um teto de dimensionamento calculado no cenário base, densidade 1,225 e velocidade normal equivalente a 0,85×15=12,75 m/s. O teto fica fixo quando variam Cp, rendimento e densidade. Cenários mais favoráveis podem alcançá-lo antes. O teto não é uma potência nominal garantida de hardware.

Quando a potência potencial supera esse teto, o cálculo **pressupõe controle capaz de reduzir a extração aerodinâmica** até a potência mecânica correspondente ao teto. A potência potencial restante fica registrada como não extraída. Portanto, um `min()` não representa eliminação de energia: esta versão assume redução de captação, não dissipação elétrica em resistência. Se o protótipo limitar somente a entrega ao barramento e continuar extraindo potência mecânica, o excedente precisará de um destino, com modelo térmico e elétrico adicional. A seleção e a eficácia desse controle ainda pertencem ao desenvolvimento.

Finalmente:

\[
P_{liq}=P_{e,barramento}-P_{aux,módulos}-P_{supervisão}.
\]

Potência líquida negativa significa que os consumidores reservados requerem alimentação externa. `positive_available_bus_W` registra somente a parcela positiva, mas o campo assinado `electrical_net_bus_W` permanece no CSV. Nenhum desses campos representa autonomia do corpo completo.

## 5. Cargas e movimento

A referência de força normal usa:

\[
F_{rotor}=\tfrac12\rho v_n^2 A C_T,
\quad F_{anel}=\tfrac12\rho v_n^2 A_{anel}C_D.
\]

Adotam-se **Ct=0,70 e Cd anular=1,0**, independentes do Cp escolhido. Os pares Cp/Ct ficam abaixo do envelope ideal de disco atuador na sua ramificação de baixa indução [2], conferência que serve apenas como verificação de consistência. Ela não estabelece os coeficientes reais. O Ct não é recalibrado com rotação, passo ou controle; portanto as forças são referências paramétricas, não uma solução aerodinâmica de cada regime.

O corte de geração não zera a carga. `cargas_referencia_30m_s.csv` acrescenta uma referência de **face obturada alinhada**, com Cd=1,2, densidade 1,225 e velocidade 30 m/s sobre os discos externos completos. Não é limite superior certificado. A força sobre o corpo, as superfícies laterais, rajadas, momento devido à distribuição real e resistência estrutural ficam fora desse cálculo. O momento exemplificado a 1 m de braço é apenas F×1 m; o braço efetivo deverá vir da geometria e dos apoios.

O apêndice de movimento usa vento externo de 0/6/10/15 m/s e velocidade corporal ao longo de x de −5/−1,5/0/1,5/5 m/s. Registra `F_normal×v_corpo,x` como trabalho aerodinâmico de referência sobre o corpo. Ao mover a captação contra ar parado, pode haver geração, mas ela está associada a trabalho mecânico de deslocamento. O campo que subtrai o trabalho oposto é diagnóstico, sem incluir eficiência da marcha ou todos os arrastos. Não é balanço de missão validado.

## 6. Rotação e Reynolds

Os campos cinemáticos usam **λ=3** apenas como exemplo:

\[
n=\frac{60\lambda v_n}{\pi D}.
\]

Não é velocidade ótima, livre ou controlada demonstrada. Não se vincula esse λ automaticamente aos Cp assumidos. Mesmo fora da faixa de geração, os campos apenas mostram a referência cinemática; não preveem que o rotor esteja girando nessa velocidade.

Também se calcula `Re_D=ρv_nD/μ`, com μ=1,8×10⁻⁵ Pa·s mantida como referência. Este é Reynolds baseado em diâmetro. O Reynolds relevante para um perfil da pá depende da corda e da velocidade relativa local, incluindo a rotação. A literatura de microrrotores [3] justifica investigar esses efeitos; não autoriza transportar a performance de uma turbina grande para um rotor de 80 mm.

## 7. Reprodução e verificação

```bash
python estudo_eolico_r002.py
python estudo_eolico_r002.py --out pasta_de_reproducao
```

O cálculo usa apenas a biblioteca padrão do Python. `graficos_r002.py` requer Matplotlib e lê os resultados para gerar PNG e SVG.

As verificações abrangem balanços, limites de potência, sinal da potência líquida, área igual, vento nulo, movimento em ar parado, corte sem apagar cargas, conversão de diâmetros e dependências cúbica/quadrática. O maior resíduo de contabilidade energética observado foi **3,55×10⁻¹⁴ W**, abaixo da tolerância de 10⁻¹⁰ W. Essa conferência trata da implementação da formulação, sem validação física.

`varredura_completa.csv` inclui todas as combinações da configuração. Não contém apenas os casos mais favoráveis. O JSON de configuração, o código e o dicionário de dados permitem reproduzir os valores. O resumo é uma seleção identificada de 24 linhas; o conjunto completo permanece separado.

## 8. Fontes primárias e fronteiras

1. **US Department of Energy, Small Wind Guidebook.** [Página oficial](https://www.energy.gov/cmei/systems/windexchange/small-wind-guidebook). Fundamenta a relação entre potência, área, densidade, velocidade e coeficiente de potência. Seus exemplos de turbinas comerciais não foram usados como especificações destes módulos.
2. **Van Kuik e Bierbooms, Introduction to wind turbine design, DUWIND, 2002.** [Material institucional](https://ocw.tudelft.nl/wp-content/uploads/Introduction_to_wind_energy_design.pdf). Utilizadas as relações de energia, momento, disco atuador e definições de Cp/Ct. Outros capítulos históricos não foram adotados como normas atuais.
3. **Bourhis, Pereira e Ravelet, Experimental investigation of the effects of the Reynolds number on the performance and near wake of a wind turbine.** Renewable Energy 209 (2023), 63–70. [DOI 10.1016/j.renene.2023.03.093](https://doi.org/10.1016/j.renene.2023.03.093). [Registro do artigo](https://www.sciencedirect.com/science/article/pii/S0960148123003944). O registro indexado foi consultado; a abertura direta encontrou indisponibilidade. A fonte sustenta a necessidade de caracterização dos efeitos de escala, sem fornecer Cp para os módulos propostos. Bibliografia conferida pela sessão coordenadora.
4. **Nanos et al., Design, steady performance and wake characterization of a scaled wind turbine with pitch, torque and yaw actuation.** Wind Energy Science 7 (2022), 1263–1287. [Artigo aberto](https://wes.copernicus.org/articles/7/1263/2022/), [DOI 10.5194/wes-7-1263-2022](https://doi.org/10.5194/wes-7-1263-2022). Oferece metodologia experimental de caracterização; seu rotor e seus ajustes de yaw não foram transplantados numericamente.

A seleção e a leitura dos documentos `_databank` são registradas separadamente nos cadernos e catálogo da R002. Este código operacionaliza hipóteses explícitas de pré-dimensionamento. Nenhum parâmetro foi apresentado como medição desse acervo.
