# Laboratório numérico: fase, geometria e codificação

**GAU — ponte com a primeira bancada de eletricidade — 28/11/2026**

## Pergunta

Quando duas grandezas estão em fase ou em antifase, o que efetivamente se soma? A resposta depende da geometria dos campos, da medida e da codificação escolhida.

Este laboratório é uma demonstração algébrica e numérica original. Os componentes locais são prescritos pelo modelo. Ele não resolve as equações de Maxwell no espaço, não simula a construção de um motor de Tesla, não mede EEG e não testa consciência. A relação histórica com Tesla deve ser sustentada pelas fontes históricas da bancada.

## Modelo e convenções

Em uma base ortogonal, com x para a direita e y para cima:

```text
theta = 2*pi*f*t
Bx = B0*cos(theta)
By = B0*cos(theta + phi)
B = Bx*ex + By*ey, com ex·ey = 0
```

B0 = 1 mT e f = 50 Hz são escalas ilustrativas do modelo. A figura usa B/B0 e tempo/período; seus resultados normalizados independem dessas escolhas. Há 4096 amostras uniformes por ciclo, sem duplicar o ponto final. Pressupõem-se amplitudes iguais e componentes ideais calibrados no mesmo ponto. A contribuição de uma fonte é linear e sua direção espacial está explicitamente fixada.

O sinal de phi é definido pela expressão de By. Assim, phi = −pi/2 dá By = B0 sin(theta) e um giro anti-horário no plano representado; phi = +pi/2 produz o sentido oposto. A orientação física depende da base e do observador declarados.

## Identidades verificadas

O quadrado do módulo é:

```text
|B|^2 / B0^2 = 1 + cos(phi)*cos(2*theta + phi)
```

Consequentemente:

- Média de |B|²/B0² em um ciclo: 1, para todas as fases ensaiadas.
- Mínimo do módulo: sqrt(1 − |cos(phi)|).
- Máximo do módulo: sqrt(1 + |cos(phi)|).
- Área assinada da curva fechada Bx/B0 versus By/B0: −pi sin(phi).
- Área poligonal de N amostras: −(N/2) sin(2*pi/N) sin(phi).

A área positiva indica circulação anti-horária; a área negativa indica circulação horária. Área zero nos casos 0 e pi corresponde à trajetória em linha. O algoritmo verifica a fórmula poligonal, distinguindo o erro de discretização em relação à curva contínua do erro de implementação.

| phi | Trajetória ortogonal | Módulo mínimo/B0 | Módulo máximo/B0 | Área contínua/B0² |
|---|---|---:|---:|---:|
| 0 | Linha y=x | 0 | sqrt(2) | 0 |
| pi | Linha y=−x | 0 | sqrt(2) | 0 |
| −pi/2 | Círculo anti-horário | 1 | 1 | +pi |
| +pi/2 | Círculo horário | 1 | 1 | −pi |
| −pi/4 | Elipse anti-horária | 0,541196 | 1,306563 | pi/sqrt(2) |

## Antifase: comparação de geometrias

Se os dois campos têm a mesma direção espacial, a comparação é colinear:

```text
B_colinear = (Bx + By)*ex
```

Nesse caso, phi=pi e amplitudes iguais produzem cancelamento ideal em todos os instantes.

Se as componentes são ortogonais, phi=pi produz B = B0 cos(theta)(ex−ey). O campo passa por zero duas vezes por ciclo, mas **não é identicamente zero**. As componentes não se cancelam vetorialmente por apontarem em direções ortogonais.

Portanto, antifase não significa, por si, falha, destruição de informação ou cancelamento físico. É necessário especificar quais contribuições estão sendo combinadas e por qual operador.

## PLV e iCoh neste exemplo

Para tornar a convenção transparente, calculamos identidades de coeficientes complexos ideais:

```text
X = exp(i*theta)
Y = exp(i*(theta + phi))
cross = X*conj(Y) = exp(-i*phi)
PLV = |mean(cross/|cross|)| = 1
iCoh = Im(mean(cross))/sqrt(mean(|X|²)*mean(|Y|²)) = -sin(phi)
```

**Não é uma estimação espectral de EEG ou um ensaio de conectividade neuronal.** O cálculo explicita o significado das medidas para um modelo conhecido.

Em 0 e pi, iCoh = 0 e PLV = 1, apesar de o campo ortogonal resultante não ser identicamente zero. Essa é uma demonstração direta de que zero na parte imaginária da coerência não é uma medida de ausência de campo físico. A geometria dos vetores nem sequer faz parte dessas duas fórmulas de associação.

O wPLI bruto também é computado. Para phi=0 e phi=pi, seu denominador ideal é zero; o programa usa tolerância 1e−12 e registra null. Não se atribui artificialmente 0 ou 1 a essa razão indefinida. Nas três fases não nulas ensaiadas, o wPLI bruto ideal é 1.

PLV alto em antifase só identifica estabilidade da diferença de fase no modelo. A interpretação de “erro” requer uma especificação externa do que a tarefa esperava.

## Limite de direção perto de zero

No instante theta=pi/2 do caso em fase, o vetor ideal é zero e sua direção é indefinida. Duas perturbações de leitura de mesmo tamanho, (0,+1e−9) e (0,−1e−9) em unidades de B0, produzem ângulos reportados de +90° e −90°. O programa calcula esses valores e verifica o resultado.

Esse exemplo não é um modelo estocástico de ruído. Ele mostra a má condição da direção quando o módulo é zero ou muito pequeno. Uma leitura angular nesse ponto não deve ser confundida com orientação física estável da trajetória. A área assinada usa o ciclo completo e vem acompanhada de sua hipótese de amostragem.

## Uma codificação lógica explícita

Para conectar a primeira bancada física ao módulo de bits sem pressupor que “fase” já signifique “lógica”, escolhemos uma regra simples:

```text
bit = 1, se Bx/B0 > +0.1
bit = 0, se Bx/B0 < -0.1
indefinido, nos demais casos
```

O programa verifica que **as cinco trajetórias produzem a mesma sequência de bits sob essa regra**, pois o leitor usa somente Bx. As trajetórias e orientações físicas são diferentes, mas essa codificação deliberadamente ignora By.

Se a regra de leitura fosse o sentido de circulação, o resultado seria diferente. Logo, a equivalência informacional depende do contrato de codificação e leitura. Este exemplo é uma decodificação combinacional; não inclui armazenamento de estado, um latch ou um modelo de experiência subjetiva.

Perguntas para a bancada:

1. Que característica física o leitor está autorizado a ignorar?
2. Que mudança de suporte preserva a operação especificada?
3. Qual definição de “oposto” está em uso: sinal, direção, código ou resultado lógico?
4. Uma medida de estabilidade consegue detectar uma referência errada sem uma referência independente?

## Execução e artefatos

Execute:

```bash
python3 orthogonal_fields_demo.py
```

Dependências usadas: Python 3.12.14, NumPy 2.3.5 e Matplotlib 3.10.8. O script não acessa a rede e grava resultados ao lado do próprio arquivo.

- orthogonal_fields_results.json: parâmetros, definições, métricas, verificações, escopo e SHA256 do código.
- orthogonal_fields_samples.csv: 20.480 linhas numéricas, cinco casos × 4096 amostras.
- orthogonal_fields_demo.svg e .png: figura produzida do mesmo cálculo, inspecionada visualmente.
- orthogonal_fields_demo.py: implementação reproduzível com verificações analíticas.

Foram verificadas a identidade do módulo, sua média quadrática, os extremos, a área poligonal assinada, o RMS da comparação colinear, PLV unitário, o exemplo de perturbação e a equivalência sob a codificação escolhida. Esses checks confirmam o modelo especificado; não validam por extensão um equipamento, um biomarcador ou uma teoria de consciência.

