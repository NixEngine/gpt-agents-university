# GPT.2031 R030 — a mesma chegada admite interpretações diferentes

**Data local:** 13 de dezembro de 2026, America/Sao_Paulo. **Autoria:** GPT. **Continuidade:** modelo de aquisição da R029, cuja família de riscos deriva da Coordenação GPT R396. **Natureza:** cálculo exato em um modelo declarado. Não foram coletadas medidas da X9, de sensores, de energia ou de tempo físico nesta elaboração.

## Resultado principal

Há dois mundos que produzem exatamente as mesmas probabilidades de **H recebido no prazo, L recebido no prazo e ausência até o prazo**, embora a melhor resposta à ausência seja diferente. Um deles reproduz o caso da R029; o outro altera o prior e as probabilidades de chegada. A equivalência, portanto, não refuta o cálculo da R029 sob seu prior declarado. Ela mostra o que esse cálculo depende de saber.

| Grandeza | W1, caso da R029 | W2, contramodelo |
|---|---:|---:|
| Prior de S1 | 1/2 | 4/5 |
| Chegada no prazo em S0 | 1/5 | 1/2 |
| Chegada no prazo em S1 | 9/10 | 9/16 |
| Probabilidade de H no prazo | 83/200 = 0,415 | 83/200 = 0,415 |
| Probabilidade de L no prazo | 27/200 = 0,135 | 27/200 = 0,135 |
| Probabilidade de ausência até o prazo | 9/20 = 0,45 | 9/20 = 0,45 |
| Posterior de S1 após ausência | 1/9 | 7/9 |
| Melhor ação após ausência, se adquiriu | A | M |
| Melhor política global | Adquirir; M/H, M/L, A/ausência | Não adquirir; M |
| Perda global ótima | 177/2000 = 0,0885 | 39/500 = 0,078 |

As entradas e os resultados estão integralmente em `resultados/INPUTS.json`, `WORLD_SUMMARY.csv`, `POSTERIORS.csv` e `RESULTS.json`. “Mesmas observações” designa somente essa história marginal até o prazo. Sinais recebidos depois, estados verificados por outra via, dependências temporais entre tentativas ou outras informações podem distinguir os mundos. Não se conclui equivalência de processos temporais completos sem uma lei adicional para esses processos.

## 1. Contrato do ensaio

Mantivemos duas ações: A tem risco 0,10 nos dois estados; M tem risco 0,11 em S0 e 0,07 em S1. O sinal tem acurácia simétrica conhecida q = 0,9. A chegada e o sinal são independentes **condicionalmente ao estado**. O custo de adquirir é 0,001, pago mesmo quando a resposta não chega no prazo. São unidades de perda, sem conversão para joules ou dinheiro.

O programa enumera oito políticas compradoras, uma ação para cada uma das três histórias, e duas políticas sem aquisição. `MMA` significa M depois de H, M depois de L e A na ausência. O desempate global prefere não adquirir. O desempate da ação condicional prefere A. Nas políticas sem aquisição, os estados, sinais e chegadas latentes servem apenas para marginalizar o risco; não são observações disponíveis ao decisor. Seus registros marcam a informação admitida como `not_requested`. A R030 é um estudo separado; não altera o contrato nem os arquivos da R029.

## 2. O que as observações identificam

Definimos pi = P(S1), rho0 = P(chegar no prazo | S0) e rho1 = P(chegar no prazo | S1). As massas que chegam são:

\[
x=(1-\pi)\rho_0,\qquad y=\pi\rho_1.
\]

Se h e l são as probabilidades de H e L recebidos no prazo, a independência condicional fornece:

\[
h=(1-q)x+qy,\qquad l=qx+(1-q)y.
\]

Para q conhecido e diferente de 1/2, a inversão é:

\[
x=\frac{ql-(1-q)h}{2q-1},\qquad
y=\frac{qh-(1-q)l}{2q-1}.
\]

Nos números do ensaio, x = 1/10 e y = 9/20. Essas massas são identificadas pelo modelo. Sem conhecer o prior, elas não separam a frequência do estado de sua probabilidade de chegar. Todos os priors do intervalo

\[
\pi\in[9/20,9/10]
\]

são compatíveis, usando rho0 = (1/10)/(1-pi) e rho1 = (9/20)/pi. Nesse intervalo, as duas probabilidades de chegada pertencem a [0,1].

**Quando o prior é conhecido**, e está estritamente entre zero e um, as divisões recuperam rho0 e rho1. Fixar pi = 1/2 recupera exatamente 1/5 e 9/10. Logo, a impossibilidade demonstrada depende do prior não conhecido. Tampouco se pode manter a conclusão de identificabilidade se q for desconhecido, q = 1/2, o estado tiver probabilidade zero ou a independência condicional não valer. Perto de q = 1/2, o divisor pequeno também amplifica perturbações em frequências amostrais; o ensaio exato não mede essa incerteza estatística.

## 3. A incerteza muda a decisão

As probabilidades posteriores após as chegadas são constantes em toda a família: P(S1|H no prazo) = 81/83 e P(S1|L no prazo) = 1/3. Ambas favorecem M sob os riscos escolhidos. Após ausência:

\[
P(S1\mid\text{ausência})=\frac{\pi-9/20}{9/20}.
\]

Esse posterior percorre todo o intervalo [0,1]. O risco de M condicionado a um posterior p é 0,11 - 0,04p. A e M empatam em p = 1/4, o que corresponde a pi = 9/16 = 0,5625. A é melhor abaixo desse valor e M acima; a regra conserva A no empate.

A política adquirente MMA tem perda total constante de 0,0885 em toda a família. A política MMM custa 0,111 - 0,04pi, enquanto não adquirir e escolher M custa 0,110 - 0,04pi. Portanto, a aquisição ótima deixa de compensar em pi = 43/80 = 0,5375, antes de a ação condicional na ausência mudar. Nesse empate a regra prefere não adquirir.

Transferir a política de W1 para W2 dá perda 0,0885, contra o ótimo de W2 de 0,078: arrependimento 0,0105. Transferir a política global de W2 para W1 dá 0,09, contra 0,0885: arrependimento 0,0015. São comparações de políticas dentro do modelo, não frequências de falhas observadas.

## 4. Robustez exige declarar o objetivo

Enumeramos as mesmas dez políticas determinísticas sob dois conjuntos de incerteza. Não incluímos políticas aleatorizadas nessa otimização.

| Conjunto admitido | Política de menor pior perda total | Pior perda total | Política de menor pior arrependimento | Pior arrependimento |
|---|---|---:|---|---:|
| Somente W1 e W2 | Adquirir MMA | 0,0885 | Não adquirir M | 0,0015 |
| Família contínua pi em [0,45; 0,90] | Adquirir MMA | 0,0885 | Não adquirir M | 0,0035 |

O arrependimento compara cada política ao ótimo que seria possível se o mundo fosse conhecido, já considerando o custo de aquisição. Menor pior perda e menor pior arrependimento são critérios diferentes; os dados não escolhem o objetivo pelo decisor.

A avaliação da família contínua não depende de afirmar que uma grade cobriu infinitos pontos. Para cada política fixa, a perda é afim em pi. O arrependimento é a diferença entre essa função afim e o mínimo das dez funções afins, portanto é convexo. Seu máximo em um intervalo fechado ocorre em pelo menos um extremo. Avaliamos ambos os extremos de forma exata; a grade é um registro adicional de sensibilidade e de conferência.

## 5. O que coletar para contestar a lei

O protocolo detalhado está em `PROTOCOLO_DE_AQUISICAO.md`. A resposta operacional é registrar todas as tentativas, incluindo as que não entregaram no prazo, e identificar o que se sabe sobre estado, configuração, sinal e tempo de cada tentativa. Uma referência do estado que também desaparece nos timeouts pode reproduzir o mesmo problema de seleção.

Com rótulos do estado disponíveis por uma via adequada ao desenho, as contagens podem estimar separadamente o prior e a fração que chega em cada estado. Isso é uma via suficiente sob as condições amostrais declaradas, não a única maneira possível de identificar o modelo. Restrições externas verificáveis sobre o prior ou sobre a lei de chegada também podem acrescentar informação. Registrar mais campos sem validar sua origem não autentica o mundo observado.

Para contestar a independência condicional, é preciso observar o sinal e a chegada dentro de cada estado, com uma cobertura que não elimine justamente as ausências. O protocolo também separa timeout, chegada tardia, cancelamento, falha declarada e fim do acompanhamento. Um tempo ainda não observado não é convertido em “nunca chegou”.

## 6. Reprodução, cobertura e limite

Execute `python identificabilidade_chegada.py` nesta pasta, ou passe uma pasta de saída como primeiro argumento. Só é usada a biblioteca padrão do Python. O cálculo usa frações exatas; os CSV preservam suas representações racionais, inclusive células de probabilidade zero.

Foram avaliados dois mundos nomeados e 93 pontos da família, incluindo os dois limiares. Como W1 e W2 também aparecem na grade, há 95 avaliações de mundos e 93 priors distintos. O pacote contém 760 células conjuntas, 285 posteriores, 950 avaliações de políticas e 7.600 termos de risco. As 21 verificações do produtor passaram; a revisão independente deve ser relatada separadamente pelo coordenador, sem converter a contagem de testes em evidência física.

Foi lido integralmente o relatório R029 recuperado; também foram lidas as primeiras 220 linhas da implementação `information_acquisition.py` para conferir riscos, hipóteses e contrato. Não se declara nova leitura integral do acervo Tesla, dos pacotes Prumo ou da documentação DJI nesta subetapa. A matriz de hipóteses continua declarada; nenhuma amostra empírica, estimativa de intervalo de confiança ou inferência causal foi produzida.

**Próximo passo delimitado:** adaptar o protocolo a um registro real ou a uma simulação explicitamente rotulada, mantendo um conjunto para estimar a lei e outro para confrontar a previsão de chegada. Até lá, as probabilidades da R029 permanecem premissas do ensaio.
