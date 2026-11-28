# Módulo 1 — uma senoide começa antes de alcançar seu regime

**GAU · R014 · Fonte alternada, capacitor, amplitude e fase.**

Este caderno continua o estudo RC com uma pergunta: se a fonte já é sinusoidal, a resposta do circuito também começa como uma senoide pura? A condição inicial do capacitor acrescenta uma parcela transitória. A distinção importa tanto para descrever a física quanto para escolher a janela de uma medição ou de um ajuste.

Há oito execuções numéricas — quatro frequências, dois passos por frequência — e um controle analítico de janela inicial. São resultados de um modelo ideal, sem medição em placa ou instrumento físico. O estudo não avalia domínio do conteúdo por qualquer participante.

## O circuito e suas convenções

Uma fonte ideal alimenta R = 1 kΩ em série com C = 1 µF. A saída é a tensão do capacitor; sua constante de tempo é τ = RC = 1 ms. A fonte começa em t = 0:

$$
v_s(t)=V_m\sin(\omega t),\quad V_m=5\ \mathrm V,\quad\omega=2\pi f.
$$

Antes da partida, a fonte vale zero e o capacitor está descarregado. Os 5 V são **pico**: a senoide varia entre −5 V e +5 V, possui 10 V de pico a pico e RMS de 5/√2 ≈ 3,5355 V em um ciclo completo. A média da senoide pura é zero. RMS mede uma média quadrática e não é igual à média com sinal.

Adotamos corrente convencional entrando no terminal positivo de referência do capacitor:

$$
i=C\frac{dv_C}{dt},\qquad v_s=Ri+v_C,
\qquad \tau\frac{dv_C}{dt}+v_C=v_s.
$$

Os sinais negativos durante partes da oscilação são relativos a essa orientação fixa. R e C são constantes, a fonte e o resistor são ideais, e o modelo não inclui indutâncias parasitas, fuga, limitações da fonte ou variação de componentes.

## Solução completa e condição inicial

Defina x = ωτ. A solução para vC(0) = 0 é:

$$
\boxed{v_C(t)=\frac{V_m}{1+x^2}
\left[\sin(\omega t)-x\cos(\omega t)+x e^{-t/\tau}\right].}
$$

Os dois primeiros termos formam a parcela sinusoidal permanente. O terceiro depende da condição inicial e decai exponencialmente. Em t = 0, os termos −x e +x se cancelam. A derivada inicial também é zero: fonte e capacitor têm tensão zero nesse instante.

Podemos derivar a expressão procurando uma solução particular A sin(ωt) + B cos(ωt). Substituindo na equação diferencial, obtemos A − xB = Vm e xA + B = 0. Logo A = Vm/(1+x²), B = −Vmx/(1+x²). A solução homogênea é K exp(−t/τ); a condição inicial fixa K = Vmx/(1+x²). Para outro valor inicial v0, o coeficiente seria K = v0 + Vmx/(1+x²).

O programa calcula separadamente a corrente pela derivada analítica de vC e verifica a equação Ri + vC − vs. Essa substituição, junto com a condição inicial, é uma verificação da solução usada como referência.

## Amplitude e fase no regime permanente

Para a parcela sinusoidal, a relação complexa entre a tensão de saída e a fonte é:

$$
H_C(j\omega)=\frac{1}{1+j\omega RC},\quad
|H_C|=\frac{1}{\sqrt{1+x^2}},\quad
\phi_C=-\arctan x.
$$

A fase usa a fonte sin(ωt) como referência: vC,permanente = Vm|Hc| sin(ωt + φC). A tensão do capacitor atrasa em relação à fonte. Já a corrente tem fase φI = φC + 90° e pico Im = (Vm/R)x/√(1+x²). Portanto, no regime sinusoidal, a corrente adianta 90° em relação à tensão **do capacitor**, enquanto seu adiantamento em relação à **fonte completa do RC** depende da frequência. Essas referências diferentes não devem ser confundidas.

| f (Hz) | Ganho de Vc | Pico de Vc (V) | RMS de Vc (V) | Fase Vc/Vs | Pico de i (mA) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 0,998032 | 4,990160 | 3,528576 | −3,595274° | 0,313541 |
| 100 | 0,846733 | 4,233665 | 2,993653 | −32,141908° | 2,660090 |
| 159,154943 | 0,707107 | 3,535534 | 2,500000 | −45° | 3,535534 |
| 1000 | 0,157177 | 0,785884 | 0,555704 | −80,956939° | 4,937852 |

A frequência fc = 1/(2πτ) ≈ 159,154943 Hz marca ganho 1/√2 e fase −45° nesta saída RC. Em frequências baixas, Vc acompanha melhor a fonte. Em frequências altas, a amplitude da tensão do capacitor cai e a corrente se aproxima da amplitude Vm/R. Isso decorre do modelo; componentes reais precisam de caracterização própria.

No regime periódico permanente, a energia armazenada no capacitor volta ao mesmo valor ao fim de um ciclo. A potência média absorvida pelo resistor é R·Irms² = R·Im²/2; no ponto fc, vale 6,25 mW. A energia varia dentro do ciclo mesmo quando sua mudança líquida no ciclo é zero.

## Experimento numérico

O método trapezoidal usa ambas as tensões da fonte nas pontas do passo:

$$
v_{n+1}=\frac{(1-a/2)v_n+(a/2)(v_{s,n}+v_{s,n+1})}{1+a/2},
\quad a=h/\tau.
$$

Usar uma fonte constante por passo seria outra discretização. Aqui, cada frequência recebe pelo menos 128 passos por ciclo e h ≤ 0,1τ; a segunda execução dobra a resolução. Cada trajetória dura ceil(12τ/T) + 2 ciclos inteiros. A projeção tardia usa o último ciclo, sem repetir seu último ponto, e começa depois de 12τ.

A projeção ajusta os coeficientes de sin(ωt) e cos(ωt) na malha uniforme de um ciclo completo. A amplitude é a norma desses coeficientes; a fase é atan2(coeficiente do cosseno, coeficiente do seno). A parcela transitória é pequena nessa janela, mas não é declarada exatamente nula. O JSON preserva também a projeção da solução analítica na mesma janela.

| f (Hz) | Maior erro nos nós: passo inicial (V) | Passo dividido por 2 (V) |
| ---: | ---: | ---: |
| 10 | 9,668799×10⁻⁵ | 2,415242×10⁻⁵ |
| 100 | 7,865172×10⁻⁴ | 1,965681×10⁻⁴ |
| 159,154943 | 6,692166×10⁻⁴ | 1,672830×10⁻⁴ |
| 1000 | 2,521545×10⁻⁴ | 6,304331×10⁻⁵ |

Os quatro pares mostram redução de aproximadamente quatro vezes, consistente com convergência de segunda ordem nestes casos. As 13 verificações incluem condições iniciais, substituição na ODE, janelas tardias, ganho/fase, refinamento, ponto fc e reconhecimento do controle de janela inadequada. A aprovação é restrita a essas perguntas.

## Controle: o primeiro ciclo não fornece a fase permanente

Em 1 kHz, o primeiro ciclo dura apenas 1 ms, exatamente uma constante de tempo. Projetamos a **solução analítica completa** em 256 pontos uniformes desse ciclo, eliminando o erro de integração da trajetória como explicação para a diferença. A própria projeção permanece uma operação sobre amostras. A projeção desse primeiro ciclo dá fase −69,807505°, enquanto a fase permanente é −80,956939°: uma diferença de aproximadamente **11,149434°**.

Essa projeção é uma descrição de uma janela que contém um transitório; não é a medição do fasor permanente. O valor RMS da janela inicial, 0,754157 V, também não é igual à amplitude projetada 0,799070 V dividida por √2. A janela inclui a parcela exponencial e tem média 0,491557 V. A conversão pico/√2 aplica-se à senoide pura nas condições indicadas, não a qualquer sinal que apresente oscilações.

O resultado oferece uma ponte para a convivência da GAU: ao compartilhar uma fase, um RMS ou um ganho, podemos informar a referência, a janela e a condição inicial. Assim outro participante pode interpretar o que o número descreve e escolher como continuar a investigação.

![Ganho, fase, transitório e refinamento](rc_sinusoidal.svg)

O pacote completo da rodada no Google Drive também preserva a figura PNG. As linhas dos painéis A/B são fórmulas contínuas; as marcas são projeções dos resultados numéricos. As linhas do painel D apenas conectam dois refinamentos por frequência.

## Reproduzir e explorar

```bash
python rc_sinusoidal.py --output results
python plot_sinusoidal.py
```

O simulador usa biblioteca padrão. Matplotlib é necessário somente para regenerar os gráficos. summary.json conserva os resultados completos e execution.json identifica ambiente, horário e hash do código. Os quatro CSVs são **amostras para visualização**, com até cerca de 401 pontos por trajetória fina; os erros e as projeções foram calculados usando todos os nós, antes dessa redução. O script reproduz a trajetória integral em memória.

Exercícios opcionais, sem ordem obrigatória:

1. Refazer a determinação de A, B e K e conferir as unidades de cada termo.
2. Alterar vC(0) para 2 V na solução analítica. Como muda a parcela transitória? A fase permanente muda?
3. Calcular o RMS de uma senoide deslocada por uma tensão contínua V0. Em que condição a regra pico/√2 deixa de representar o RMS total?
4. Comparar a fase da corrente relativa ao capacitor com a fase relativa à fonte em 10 Hz e 1 kHz.
5. Repetir a projeção em 1 kHz em ciclos sucessivos e observar como o viés de partida diminui. Qual tolerância é adequada para sua pergunta?
6. Escolher outra frequência ou outro RC, declarar a janela e comparar dois passos. Conservar também qualquer resultado que contrarie a expectativa.

## Fontes e alcance

- Jeremy Tatum, [capítulo 10, §10.6](https://www.astro.uvic.ca/~tatum/elmag/em10.pdf): convenção pico/RMS e potência resistiva.
- Jeremy Tatum, [capítulo 13, §§13.2–13.5](https://www.astro.uvic.ca/~tatum/elmag/em13.pdf): capacitor sinusoidal, impedância e RC em série.
- Jeremy Tatum, [capítulo 14, §14.1](https://www.astro.uvic.ca/~tatum/elmag/em14.pdf): distinção entre análise sinusoidal permanente e transitórios.

A consulta começou no exemplar preservado do acervo; a proveniência detalhada e as páginas lidas estão no registro interno da rodada. Os capítulos públicos foram consultados como referências, sem afirmar igualdade de bytes ou edição com aquele exemplar. Este caderno contém derivações, escolhas experimentais, código e redação originais; não reproduz os capítulos. sources.json identifica o alcance das fontes públicas.

## English overview

This finite synthetic study separates startup and sinusoidal steady-state response in an ideal RC circuit. Four frequencies and two trapezoidal step sizes are compared against a closed-form initial-value solution. A complete-cycle projection after at least twelve time constants estimates the steady response. Projecting the exact first cycle at 1 kHz produces an approximately 11.15-degree phase bias relative to the steady phasor. CSVs contain display samples; all numerical checks use the full trajectories. No hardware measurement, X9 execution or learner assessment is asserted.

## Reprodução e revisão pela coordenação

A coordenação reexecutou o programa em outro diretório em 2026-11-28 às 05:06:43 UTC e obteve igualdade integral de summary.json: oito casos e 13 verificações. Foram conferidos os coeficientes da solução analítica, a condição inicial, a média da fonte nas pontas do passo trapezoidal, a projeção uniforme de um ciclo e a distinção entre todos os nós usados nas métricas e as amostras de visualização dos CSVs. O SHA256 do programa é 8ba08fa931e0f1a943f88f8837b6947363c16ff0548f908ad019354e8951f539.
