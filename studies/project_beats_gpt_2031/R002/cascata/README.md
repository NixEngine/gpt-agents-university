# W002 — Captação sequencial com rotores decrescentes

**Project Beats GPT 2031 · Bancada GPT.2031 · R002 · Versão 0.1**

Este estudo acrescenta a hipótese de turbinas sequenciais, em que o escoamento de um estágio alimenta o seguinte. Mantém W001 intacto. O objetivo é tornar calculáveis a vazão, a divisão da pressão disponível, a potência de cada estágio e os custos adicionais. É um **modelo reduzido condicionado a uma pressão de acionamento prescrita**, sem CFD, solução da captação externa, curva real de rotor ou ensaio físico.

## 1. Duas formas de diminuir os rotores

**Áreas agregadas iguais:** M240 → 4×M120 → 9×M80. O diâmetro de cada rotor diminui, mas o número de canais cresce. Cada banco mantém área de rotor agregada de aproximadamente 0,04524 m². O escoamento total é distribuído entre os módulos paralelos de cada estágio, depois reunido e redistribuído. A existência e a eficiência desses manifolds são hipóteses a desenvolver.

**Estreitamento:** M240 → M120 → M80. Cada estágio contém um único rotor. A área final equivale a 1/9 da inicial. Para uma vazão imposta constante, a velocidade média no estágio final seria nove vezes a inicial. Quando a pressão de acionamento é limitada, a vazão comum muda; não se conserva simultaneamente a vazão anterior e uma velocidade escolhida arbitrariamente.

Área aberta agregada não significa carcaça de mesma largura. Os envelopes M120 de 160 mm em matriz 2×2 reservam ao menos 320×320 mm; os M80 de 110 mm em matriz 3×3 reservam ao menos 330×330 mm, antes de folgas e suportes. Se fossem simplesmente empilhados os módulos completos de W001, suas profundidades somariam 145+85+65=295 mm, antes dos manifolds. Um cartucho de cascata compacto exigirá desenho próprio; o modelo de áreas não demonstra que ele cabe no tórax.

## 2. Formulação e fronteira energética

Admite-se escoamento estacionário, densidade uniforme e uma mesma vazão volumétrica Q ao longo do circuito. Para o banco i, com área aberta agregada Ai:

\[
U_i=Q/A_i,\qquad \dot m=\rho Q.
\]

O número de módulos no banco divide Q entre canais iguais. Esta continuidade se aplica à hipótese de circuito confinado. Rotores separados ao ar livre podem interceptar parcelas diferentes da esteira; tal configuração exige outro modelo.

Prescreve-se uma diferença de pressão total disponível:

\[
\Delta p_{disp}=C_{drive}\,\tfrac12\rho V_{ref}^2.
\]

`C_drive` não é Cp de rotor. Ele parametriza a condição de contorno suposta entre captação e descarga. Sua independência de Q é uma simplificação. Determinar essa pressão para uma tomada instalada no corpo exigirá resolver ou medir a aerodinâmica externa.

Cada estágio tem uma parcela útil de queda de pressão e uma parcela passiva:

\[
\Delta p_{work,i}=K_{work,i}\tfrac12\rho(Q/A_i)^2,
\quad \Delta p_{loss,i}=K_{loss,i}\tfrac12\rho(Q/A_i)^2.
\]

Na referência de entrada A0, a soma dos coeficientes equivalentes é:

\[
K_{eq}=K_{entrada}+K_{saída}+
\sum_i(K_{work,i}+K_{loss,i})(A_0/A_i)^2.
\]

Logo:

\[
Q=A_0\sqrt{\frac{2\Delta p_{disp}}{\rho K_{eq}}}.
\]

**Adicionar um estágio altera Q.** O modelo não reaplica a cada rotor a potência do vento livre original. A potência útil do estágio é:

\[
P_{eixo,i}=Q\Delta p_{work,i},\qquad
P_{e,i}=\eta_i P_{eixo,i}.
\]

As parcelas passivas consomem `Q Δp_loss`. O termo de saída inclui energia cinética não recuperada. O balanço completo fecha:

\[
Q\Delta p_{disp}=\sum_iP_{eixo,i}+P_{passivo+saída}.
\]

Depois das perdas eletromecânicas e dos auxiliares:

\[
P_{liq}=\sum_i\eta_iP_{eixo,i}-P_{aux}.
\]

O código registra todas essas parcelas. Valores negativos permanecem no conjunto de dados.

## 3. Hipóteses e controles

A referência usa entrada geométrica de 240 mm, densidade 1,225 kg/m³, `C_drive=0,6`, `K_entrada=1`, `K_saída=1`, `K_work=1` por estágio, `K_loss=0,5` por estágio e rendimento eletromecânico 0,70. Os auxiliares seguem os orçamentos por módulo de W001, com um supervisor único de 0,20 W. Todos esses parâmetros são hipóteses; não foram extraídos como especificações de uma máquina do acervo.

Há seis configurações:

- **S1:** um M240, com um estágio de carga útil 1.
- **S2:** M240 → 4×M120, cada estágio com carga útil 1.
- **S3:** M240 → 4×M120 → 9×M80, cada estágio com carga útil 1.
- **S3_estreita:** M240 → M120 → M80, um rotor por estágio.
- **C1_Ksum2:** um M240 com carga útil 2, igual à soma dos dois estágios de S2.
- **C1_Ksum3:** um M240 com carga útil 3, igual à soma dos três estágios de S3.

Os últimos controles evitam confundir maior carregamento total com vantagem da multiplicação dos estágios. Eles pressupõem que um estágio ajustável possa realizar a carga indicada; isso também precisa ser demonstrado no protótipo.

W002 não importa Cp, k_local, tetos de conversores ou limiares de entrada/corte de W001. Suas potências são potenciais condicionais ao circuito e ao rendimento, sem modelo de controle de operação. Casos de 25 ou 30 m/s são pontos da análise de pressão, sem declaração de funcionamento de uma máquina nessas velocidades. Comparações numéricas entre W001 e W002 exigiriam primeiro igualar as fronteiras, a geometria externa e a estratégia de controle.

## 4. O que o exemplo mostra

No cenário de 10 m/s, a pressão disponível prescrita é 36,75 Pa. S1 calcula Q=0,18731 m³/s e 1,057 W líquidos. S2 reduz Q a 0,15671 m³/s, mas aumenta a potência bruta extraída o suficiente para alcançar 1,093 W líquidos. S3 reduz Q novamente, a 0,13745 m³/s: sua potência bruta ainda cresce um pouco, porém os auxiliares adicionais levam a potência líquida a 0,842 W.

O controle de um estágio com carga total 3 chega a 1,777 W líquidos nesse mesmo cenário, superando S3 sob as perdas e os rendimentos assumidos. Isso não estabelece um vencedor universal: mostra que a comparação precisa controlar carregamento, perdas e consumo auxiliar. Vantagens reais de uma cascata poderão depender de melhor conversão, aproveitamento da rotação residual, restrições de uma máquina única ou outras propriedades ainda não modeladas.

O caso estreito calcula Q=0,02871 m³/s e 0,086 W líquidos. A continuidade aumenta as velocidades entre suas seções, enquanto a resistência equivalente reduz a vazão total. A diminuição de diâmetro por si não repõe energia.

No contrafactual que força S3 a manter a vazão de S1 a 10 m/s, a pressão requerida sobe para 68,25 Pa. A diferença de 31,5 Pa exigiria aproximadamente 5,90 W adicionais entregues ao fluido. Essa fonte adicional não está disponível na condição passiva original. `contrafactual_vazao_imposta.csv` registra a mesma comparação para todas as configurações.

## 5. Inércia, esteira e desenvolvimento

Uma inércia menor afeta a aceleração pela relação `J dω/dt=τ_aero−τ_gerador−τ_perdas`. Isso não altera a necessidade de fechar o balanço de potência em regime. W002 não simula massas de rotor ou transientes fictícios.

Também não resolve rotação residual, recuperação em estatores, estágios contrarrotativos, perfis de velocidade, separação, ruído ou desgaste. Esses fenômenos podem motivar uma cascata específica, mas exigem informação que esta aproximação não contém. A literatura de ventiladores em série ressalta o papel das transições e da condição de entrada; sua discussão é uma referência de integração, não uma medição de turbinas geradoras em série [3].

O ensaio seguinte deverá medir vazão, pressão total e estática antes/depois de cada estágio, torque, rotação e potência elétrica. A comparação precisa incluir bypass de estágios e o controle de estágio único com carga equivalente, mantendo a mesma captação e descarga. Assim se poderá saber se uma melhora decorre da cascata, da carga ou de uma mudança na vazão e na fronteira externa.

## 6. Dados e reprodução

```bash
python estudo_cascata_w002.py
python estudo_cascata_w002.py --out pasta_de_reproducao
```

O cálculo usa apenas a biblioteca padrão. `graficos_cascata.py` usa Matplotlib para gerar PNG e SVG.

São **3.888 cenários completos** e **7.128 registros de estágios**, cobrindo velocidades de referência 0/3/6/10/15/20/25/30 m/s; densidades 0,95/1,225/1,40; C_drive 0,3/0,6/0,9; K_loss 0,1/0,5/1; e K_work base 0,3/1/3. O resumo seleciona 18 casos explicitados de 6/10/15 m/s. As 6 comparações de vazão imposta ficam em arquivo separado.

As verificações confirmaram continuidade, fechamento de pressão e energia, sinal da potência líquida e os controles comparativos. Resíduo máximo de energia: **7,11×10⁻¹⁴ W**. Trata-se de consistência numérica, sem validação física. `case_id` relaciona cada cenário aos seus registros de estágio. O script usa os nomes e unidades explícitos nas colunas e na configuração.

## Fontes primárias

1. **NASA Glenn — Mass Flow Rate Equations.** [Página institucional](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/mass-flow-rate-equations/). Conservação de massa e relação entre densidade, velocidade e área.
2. **US DOE — Fundamentals Handbook, Thermodynamics, Heat Transfer, and Fluid Flow, volume 3.** [Página oficial](https://www.energy.gov/ehss/articles/doe-hdbk-10123-92); [PDF](https://www.energy.gov/sites/default/files/2026-04/DOE-HDBK-1012-92_VOL3.pdf). Balanço de energia e perdas de carga. Os coeficientes de W002 são assumidos, não tabelados desse documento.
3. **ASHRAE — Handbook, capítulo Fans.** [Capítulo oficial](https://handbook.ashrae.org/Handbooks/S24/SI/S24_Ch21/S24_Ch21_si.aspx). Definição de potência do ar, operação em série e efeitos de instalação. Os dispositivos estudados na seção de ventiladores fornecem energia ao ar; W002 extrai energia do escoamento. A referência não demonstra equivalência de desempenho entre os dois modos.
