# R003 — Pás variáveis, canais orientados e colmeia

**Project Beats GPT 2031 — caderno de aerodinâmica, 12 de dezembro de 2026.** Estudo conceitual para uma bancada externa. Não constitui desenho de fabricação, curva de desempenho medida ou comprovação de operação na Antártida. A [prancha](../desenhos/geometria_variavel_colmeia.svg) representa os mecanismos e as interfaces; a [tabela editável](../tabelas/alternativas_aero.csv) organiza as comparações.

## 1. Decisão inicial e o que a proposta permite investigar

A proposta de uma primeira turbina que muda a conformação das pás abre uma variável de controle que não estava representada nos modelos W001/W002: **o rotor pode adaptar sua resposta ao escoamento disponível, enquanto os estágios seguintes, canais e carga elétrica também são ajustados**. Não atribuímos um ganho antecipado. O objetivo é descobrir, em condições comparáveis, quais combinações aumentam a energia líquida, reduzem esforços ou ampliam a faixa de operação.

A primeira configuração de bancada deve comparar um rotor de referência com **passo integral regulável**: cada pá gira em torno de seu eixo longitudinal, e inicialmente todas recebem o mesmo comando. Essa escolha deixa uma variável geométrica principal identificável e permite medir a relação entre comando, ângulo realizado, torque e rotação. Ela é uma decisão de projeto para a primeira comparação, não uma declaração de que pitch vencerá flaps ou lamelas. O funcionamento geral do controle de passo e do embandeiramento é descrito pelo DOE; as dimensões e os limites de máquinas grandes não são transferidos para estes módulos [P1].

Manteremos três variantes: flap articulado, bordo flexível com deformação contínua e lâminas estreitas sobrepostas que formam uma pá variável. A combinação **pitch + flap** também é possível, mas deve ser avaliada depois de caracterizar separadamente cada comando. Uma persiana ou íris estacionária na entrada é outra intervenção: modifica admissão, bloqueio e distribuição do fluxo; não equivale automaticamente a modificar a pá que gira.

Na cascata proposta em R002, `1 × M240 → 4 × M120 → 9 × M80`, os grupos conservam a mesma soma de áreas dos discos. R003 preserva essa fronteira e acrescenta variáveis físicas. A soma das profundidades dos cartuchos originais continua sendo 295 mm, antes de plenums, insertos e atuadores, comparada aos 250 mm de referência do tórax. A nova prancha, portanto, é uma **bancada externa com comprimento a determinar**, não uma afirmação de encaixe corporal.

## 2. Quatro maneiras de alterar a pá

**Passo integral, β.** A geometria da seção pode permanecer rígida, enquanto o conjunto gira em torno do eixo de passo. O comando muda a incidência ao longo da pá. É necessário caracterizar atrito, folgas, torque de acionamento, velocidade de resposta, posição real e consumo. Embandeiramento é uma configuração de redução de carregamento; o ponto adequado depende do rotor construído e da direção do vento relativo.

**Flap articulado, δ.** Uma parte do bordo de fuga muda seu ângulo em relação ao restante da seção. A resposta depende da fração da corda, extensão radial, abertura da articulação e regime de escoamento. Não adotamos uma equivalência fixa entre graus de flap e graus de pitch. Gomez Gonzalez e colaboradores demonstraram controle de carregamento com flaps ativos numa turbina de 4 MW; o trabalho também explicita limites de acionamento e que seu objetivo não era validar uma estratégia específica de controle rápido em malha fechada. Isso sustenta a existência do mecanismo, sem fornecer um ganho energético nem uma solução pronta para rotores de 80–360 mm [P2].

**Bordo flexível ou morphing.** A curvatura muda continuamente, mediante uma estrutura deformável. A DTU documenta protótipos de silicone com cavidades pressurizadas, ensaiados em bancada e túnel. A possibilidade de mover apenas uma parcela da pá é relevante à resposta dinâmica, enquanto o mecanismo de acionamento continua sendo uma questão de projeto [P3]. Em nossa escala, as variáveis incluem rigidez, histerese, temperatura, deformação sob carga aerodinâmica e estabilidade do contorno. Nenhum elastômero foi selecionado ou qualificado.

**Lamelas sobrepostas.** Lâminas estreitas podem deslizar ou girar de modo coordenado para alterar curvatura, corda aparente ou abertura. Devem ser desenhadas como partes de uma pá cuja conexão estrutural e movimento relativo serão definidos. O espaçamento, recobrimento e desalinhamento podem modificar vazamento, atrito, ruído e distribuição de pressão. Esses efeitos são hipóteses a medir, incluindo a possibilidade de uma conformação superar outra. Se cada lâmina for uma pá independente, será uma variante de rotor com solidez variável, que exige outro mapa de comando e carga; não se presume equivalência entre as duas soluções. A prancha não especifica um perfil aerodinâmico nem afirma que um arranjo de escamas é fabricável, estável ou superior.

Menor massa móvel pode ajudar a rapidez de atuação, mas não determina sozinha a dinâmica: momento de inércia em torno do eixo de movimento, torque do atuador, atrito e cargas importam. Para o rotor completo, `I · dω/dt = τ_aero − τ_gerador − τ_perdas` distingue aceleração de operação sustentada. Uma partida rápida e uma potência média maior são resultados diferentes, ambos úteis e ambos a registrar.

## 3. Três funções distintas para a colmeia

### 3.1 Inserto estacionário de canais

Uma colmeia aberta pode condicionar a direção do ar. Os canais tendem a limitar componentes transversais, com efeito dependente da relação comprimento/diâmetro; telas e colmeias não têm necessariamente a mesma ação sobre as componentes do escoamento. Essa distinção aparece nos modelos da NASA para controle de admissão [P4]. Em uma instalação específica de túnel, Scheiman comparou quatro dimensões de células sem identificar superioridade geral de uma delas e observou sensibilidade a pequenos danos de instalação [P5]. Portanto, não existe nesta rodada um tamanho de célula adotado como ótimo universal.

Propomos cartuchos removíveis com três alternativas: espaçador vazio, colmeia de canais retos e aletas orientadas. A colmeia pode ser colocada antes do primeiro rotor ou entre bancos, mas essas posições são ensaios separados. Bordas, suportes, comprimento e área externa devem ser documentados em todos os controles.

### 3.2 Matriz com uma microturbina por célula

Nesse caso cada célula passa a conter um conversor, com cubo, rotor, mancais, transmissão elétrica e eventualmente controle. Não é apenas uma colmeia que retifica o ar. O número de células, sua área aberta e o espaço tomado pelas partes precisam entrar na geometria. Compararemos a área frontal externa e a soma efetiva das áreas dos rotores separadamente. A multiplicação de células não multiplica, por si só, a área de vento capturada pela mesma abertura.

Uma matriz pode oferecer modularidade e distribuir a resposta a regiões diferentes do fluxo. Sua vantagem energética depende dos rotores, das interações entre células e do custo de cada canal de conversão e controle. A hipótese permanece aberta; não foi simulada ou ensaiada nesta rodada.

### 3.3 Núcleo estrutural celular

Um núcleo entre faces pode fornecer rigidez à peça, orientar deformações ou participar de uma pá flexível. Sua função é estrutural, e faces fechadas podem impedir que o ar atravesse as células. Não se pode atribuir a esse núcleo a porosidade aerodinâmica de uma colmeia aberta. Interfaces, anisotropia, dano, histerese e dependência de escala continuam a exigir caracterização. Nenhum material ou resistência de pá construída foi definido nesta proposta.

## 4. Variáveis geométricas e balanço de pressão

Definimos `A_g` como área frontal bruta do inserto, `A_o` como área aberta real, `Q` como vazão volumétrica, `A_c` como área interna de uma célula e `P_m` como seu perímetro molhado:

\[
\phi=A_o/A_g,\qquad B=1-\phi,\qquad D_h=4A_c/P_m.
\]

Para médias incompressíveis compatíveis com essas áreas:

\[
U_g=Q/A_g,\qquad U_c=Q/A_o=U_g/\phi,\qquad
Re_h=\rho U_cD_h/\mu.
\]

`L/D_h` descreve a esbeltez hidráulica da célula. Uma forma de organizar a perda de pressão é

\[
\Delta p_{\rm perda}=\left(f_D L/D_h+\sum K\right)\rho U_c^2/2.
\]

É uma parametrização, não uma curva fornecida: `f_D` e `K` dependem do regime, entrada, saídas, rugosidade, juntas, incidência e geometria. Os coeficientes precisam usar a mesma velocidade de referência. Se uma fonte define `K` por `U_g` e outra por `U_c`, os valores não podem ser somados sem conversão. O comprimento de desenvolvimento e as interações entre células também podem limitar um modelo de duto isolado.

O Reynolds da pá, `Re_c = ρ W c/μ`, usa corda `c` e velocidade relativa `W`, que inclui rotação. Não é o Reynolds hidráulico da colmeia. Diminuir o rotor, as células ou as lâminas sem preservar essas grandezas muda o problema físico. A pressão disponível e a vazão devem ser resolvidas conjuntamente: aumentar resistência em uma bancada de pressão limitada pode mudar `Q`. Fixar `Q` com um ventilador é outro ensaio e exige registrar o trabalho fornecido pelo ventilador.

**Swirl merece uma comparação própria.** O componente tangencial deixado por um rotor pode ser útil a um estágio seguinte orientado para ele. Um inserto reto pode reduzir esse componente e também introduzir perdas; uma fileira de aletas orientadas pode redirecionar o escoamento, enquanto um rotor adequado pode trocar torque com ele. A reação das partes estacionárias deve aparecer no suporte. Medir pressão total, ângulo do fluxo e torque permite distinguir redistribuição de energia, recuperação útil e dissipação. Não colocaremos uma colmeia automaticamente diante de um segundo estágio projetado para receber swirl.

O W002 não representava curvas de pitch, eficiência dependente de conformação, recuperação de swirl ou deformação das pás. Seus resultados condicionais de pressão não decidem o mérito dessas variantes. As novas geometrias precisam fornecer dados para atualizar o modelo; reduzir perdas, adaptar carregamento e modificar eficiência são caminhos diferentes que podem atuar juntos.

## 5. Bancada comparável e alternativas

A configuração desenhada mantém uma entrada comum, primeiro rotor variável, dois bancos posteriores, tomadas de pressão e portas para insertos. O bypass liga a região anterior ao primeiro rotor à saída da bancada. Sua capacidade e seus registros serão dimensionados depois: a seta mostra conectividade, não uma vazão garantida. Há uma região de inspeção/remoção para trocar insertos sem redefinir toda a bancada.

| Alternativa | Variáveis controladas | Comparação e observáveis principais |
|---|---|---|
| A0 — referência rígida | Geometria fixa; carga elétrica e rotação caracterizadas | Referência sem inserto, com espaçadores do mesmo comprimento; `Q`, pressão total, torque, rotação e potência líquida |
| A1 — passo integral | `β`, taxa de comando, posição real, torque e energia do atuador | A0 versus A1 com a mesma fronteira de vento/pressão; mapa de carga ajustada para cada uma e controle com a mesma política |
| A2 — flap articulado | `δ`, fração da corda, extensão radial, abertura da articulação | Resposta estática, degrau e rajada; torque, carga, consumo, atraso e histerese; posição média equivalente documentada |
| A3 — morphing | Curvatura realizada, rigidez, pressão/tensão de atuação, temperatura | Deformação medida sob vento; estabilidade do contorno, ciclos, energia de atuação e potência líquida |
| A4 — lamelas sobrepostas | Número, recobrimento, abertura, alinhamento, atrito | Conformações bloqueadas primeiro; depois movimento coordenado; vazamento, carga, dinâmica e repetibilidade |
| H0/H1 — vazio/colmeia reta | `φ`, `D_h`, `L/D_h`, posição, suporte, distância ao rotor | Mesma montagem; queda de pressão total, ângulo do fluxo, distribuição de velocidade, potência e esforço axial |
| H2 — aletas orientadas | Ângulo de saída, curvatura, solidez, posição, perdas | Comparação com H0/H1; medir `V_θ`, torque dos rotores e reação no suporte |
| H3 — microturbinas por célula | Quantidade, área útil, cubos, geradores e controles | Mesma abertura externa; soma de potência e consumo por célula, estabilidade e resposta a fluxo desigual |
| H4 — núcleo estrutural | Faces, parede celular, orientação, interfaces, material | Rigidez, massa, deformação e fadiga; separação explícita de canais aerodinâmicos e células fechadas |

As células da tabela são propostas de ensaio, não resultados. Para uma triagem finita, a primeira rodada física pode usar A0/A1 e H0/H1/H2. As outras três pás e a matriz H3 permanecem candidatas para a rodada seguinte, depois de definir as articulações, superfícies, dimensões, materiais e limites de atuação. Nenhum resultado pode favorecer a versão adaptativa simplesmente porque só ela recebeu ajuste de carga: ambos os projetos devem ter controles adequados, além de uma comparação pareada sob a mesma política.

Registrar simultaneamente pressão estática/total em estações fixas, vazão, direção do fluxo, rotação, torque e tensão/corrente permite calcular `P_mec = τω` e `P_el`. O indicador energético é a integral temporal da potência líquida: geração menos atuação, controle, aquecimento e outros auxiliares incluídos na fronteira. Picos transitórios devem ser apresentados junto de energia acumulada e potência estabilizada. O arrasto total e os esforços no suporte são retornos mecânicos relevantes, mesmo quando a potência elétrica melhora.

## 6. Interface com o calor disponível na roupagem

O lábio de admissão, os suportes e a colmeia estacionária são zonas fixas candidatas a receber calor da rede térmica. Seu aquecimento muda a condição superficial e, se alterar dimensões ou o ar de forma relevante, precisa entrar nos estados de comparação. O inserto removível exige uma interface térmica também removível, com resistência de contato e eventual desconexão documentadas.

Nas pás móveis existem pelo menos duas famílias de integração a estudar: aquecimento elétrico embarcado e transferência térmica a partir do cubo por uma solução compatível com rotação e movimento de passo. A interface entre cubo, eixo e movimento de passo permanece por projetar. Contatos, juntas, condução, isolamento, vedação, massas e consumo serão determinados pela engenharia térmica/mecânica. O contorno laranja da pá indica uma **zona-alvo**, não um circuito resolvido. Calor recuperado também exige transporte e diferença de temperatura; a prioridade em tempo real entre computação, eletrônica, baterias, superfícies expostas e radiadores pertence ao supervisor integrado da R003.

## 8. Fontes primárias consultadas

- **[P1] DOE.** [Explore a Wind Turbine — Pitch System](https://www.energy.gov/cmei/systems/explore-wind-turbine-text-version). Página institucional; seção sobre passo/embandeiramento consultada. Não se adotaram números nominais de turbinas grandes.
- **[P2] Gomez Gonzalez, A.; Enevoldsen, P. B.; Barlas, T.; Madsen, H. A. (2021).** [Field test of an active flap system on a full-scale wind turbine](https://wes.copernicus.org/articles/6/33/2021/). *Wind Energy Science*, 6, 33–43. DOI: [10.5194/wes-6-33-2021](https://doi.org/10.5194/wes-6-33-2021). Resumo, descrição da configuração, objetivo e limites de acionamento consultados; não se reivindica leitura integral de todas as referências ou campanhas citadas no artigo.
- **[P3] DTU Wind and Energy Systems.** [Controllable rubber trailing edge flap for wind turbines](https://wind.dtu.dk/research/projects/completed-projects/controllable-rubber-trailing-edge-flap-for-wind-turbines). Página de projeto lida integralmente; documenta cavidades pressurizadas e ensaios. Não fornece uma qualificação polar para o módulo proposto.
- **[P4] Gedge, M. R. (1979).** [Analytical models for use in fan inflow control structure design](https://ntrs.nasa.gov/citations/19800019805). NASA-CR-159189. Metadados e resumo institucional consultados. Sustenta distinções qualitativas entre telas, colmeias e componentes do fluxo, não coeficientes de uma peça nova.
- **[P5] Scheiman, J. (1981).** [Considerations for the installation of honeycomb and screens to reduce wind-tunnel turbulence](https://ntrs.nasa.gov/citations/19810020599). NASA-TM-81868. Metadados e resumo institucional consultados. Resultados limitados à instalação e aos quatro tamanhos efetivamente testados.

**Entrega desta subetapa:** mecanismo comparável, variáveis mensuráveis, opções preservadas e desenho de conectividade. Perfis, materiais, atuadores, perdas, massa, custo, vida em fadiga, fabricação e desempenho térmico/aerodinâmico integrado continuam a exigir projeto e ensaio próprios.
