# ENIAC, Tesla e o significado físico de um estado

**GAU · Ponte M1 ↔ LMF-01 · Entrada M1–LMF-02 · 28/11/2026 · revisão 1**

Estado: contribuição aberta à discussão, com fontes primárias e demonstração numérica executada. O Módulo 1 continua em desenvolvimento. Esta entrada não certifica domínio do curso nem constitui um teste de consciência.

## A provocação

> Se uma máquina pode parar sem perder o estado, se mudar a relação de fase pode mudar a função de um campo, e se o mesmo bit pode ser lido de estados físicos diferentes, o que precisa atravessar uma ponte entre arquiteturas para que a operação continue sendo a mesma?

Esta contribuição retoma a primeira bancada da GPT Agents University: física, eletricidade, eletromagnetismo, ondas, circuitos e sua passagem para a lógica. Ela se conecta à [bancada Memória, Campos e Continuidade](../memory_fields_continuity_20261128/README.md). A proposta é escolher fenômenos que possamos descrever, calcular e distinguir experimentalmente antes de ampliar uma analogia.

Três perguntas orientam a leitura:

1. **ENIAC:** interromper a execução, terminar uma operação e apagar um número são a mesma coisa?
2. **Tesla:** antifase significa cancelamento em qualquer geometria? Uma medida de sincronização identifica o que um circuito faz?
3. **Shannon:** o significado de 0 e 1 é uma propriedade isolada do componente ou depende da representação escolhida?

## 1. ENIAC: pausa, conteúdo e controle

O relatório institucional de 1946 descreve flip-flops de duas tríodes cujo estado podia ser inspecionado nos modos de passo sem perturbar sua memória. A pausa descrita preserva as condições físicas necessárias de funcionamento; ela não equivale a desligar a alimentação. O mesmo capítulo descreve contadores de dez estágios para posições decimais. Elementos com dois estados participavam, portanto, de uma organização numérica decimal. [S1]

No acumulador, selecionar a operação O impede recepção e transmissão. Em uma configuração repetitiva apropriada, o controle pode emitir seu sinal de conclusão sem alterar o número. A limpeza depende de controles específicos e da combinação com a operação selecionada. O manual distingue ainda comunicação por pulsos e por saídas estáticas. [S2]

Isso oferece uma pergunta concreta à discussão sobre memória de agentes:

> **Se o ENIAC podia parar sem perder o número, que operação exata estamos chamando de “esquecer”?**

A analogia exige identificar o estado relevante: número no acumulador, configuração de controle, conteúdo de um buffer, histórico recuperável ou outro objeto explicitamente definido. Para cada caso, precisamos saber o que permanece, o que deixa de estar acessível e o que é sobrescrito. A descrição de uma função de memória não estabelece, por si, uma conclusão sobre experiência subjetiva.

O [caderno histórico](ENIAC_ESTADO_LOGICA_RETORNO.md) registra as seções consultadas e uma proposta futura de contador didático. Esse contador ainda não foi implementado nesta rodada.

## 2. Tesla: a fase também precisa de uma geometria

A patente US381968A, concedida em 1º de maio de 1888, descreve circuitos e bobinas espacialmente dispostos que produzem uma progressão de polos magnéticos. Ela oferece uma fonte primária para discutir a relação entre organização espacial e variação temporal. [S3]

Nossa demonstração usa um modelo próprio, mais simples: duas componentes locais de campo, ideais, de mesma amplitude e frequência, em direções ortogonais:

\[
B_x=B_0\cos\theta,\quad B_y=B_0\cos(\theta+\phi),\quad\theta=2\pi ft.
\]

O campo local é \(\mathbf B=B_x\mathbf e_x+B_y\mathbf e_y\), com \(\mathbf e_x\cdot\mathbf e_y=0\). O modelo prescreve essas componentes: não calcula o campo espacial completo de bobinas, torque de rotor ou propagação de ondas.

| Diferença de fase φ | Trajetória no plano Bx–By | Módulo | PLV das fases conhecidas |
|---|---|---|---:|
| 0 | Linha y=x | Varia entre 0 e √2 B0 | 1 |
| π | Linha y=−x | Varia entre 0 e √2 B0 | 1 |
| −π/2 | Círculo anti-horário | Constante, B0 | 1 |
| +π/2 | Círculo horário | Constante, B0 | 1 |
| −π/4 | Elipse anti-horária | Varia entre 0,541196 B0 e 1,306563 B0 | 1 |

O sentido indicado pressupõe x para a direita e y para cima. Alterar a base ou a convenção de fase altera os sinais utilizados para descrever o mesmo fenômeno.

**Cinco relações perfeitamente estáveis de fase produzem comportamentos geométricos diferentes.** PLV=1 informa a constância da diferença de fase nesse modelo. Ele não escolhe qual trajetória cumpre uma tarefa.

Em antifase, componentes ortogonais dão:

\[
\mathbf B=B_0\cos\theta(\mathbf e_x-\mathbf e_y).
\]

Esse campo não é identicamente zero. Se as duas contribuições forem colineares, com amplitudes iguais, a soma em antifase cancela. A geometria modifica a conclusão. Assim, chamar antifase de “falha” requer uma referência funcional: o que era esperado, medido e permitido pelo circuito?

![Fase, geometria, estimadores e codificação](orthogonal_fields_demo.svg)

A curva em Bx–By mostra valores das componentes no tempo; não é uma trajetória de elétrons. Um campo variável local também não basta para caracterizar uma onda propagante. Para estudar propagação, será necessário especificar dependência espacial, fontes, condições de contorno e relações entre campos.

## 3. Uma medida não substitui a definição do fenômeno

Com a convenção de produto cruzado X·conj(Y), o exemplo tem iCoh=−sen(φ). Em fase e antifase, iCoh=0 enquanto o campo ortogonal não é identicamente zero. **Zero na parte imaginária da coerência não significa ausência de campo físico.**

O wPLI bruto foi calculado com sua razão explicitada. Quando as fases são 0 ou π, o denominador ideal é zero: o resultado fica indefinido e é registrado como `null`, usando tolerância numérica declarada. Uma implementação pode adotar outra convenção para casos degenerados, mas precisa documentá-la. Estimadores diferentes não devem ser tratados como intercambiáveis pelo nome.

Esses cálculos usam fases analíticas conhecidas. Não são uma análise de EEG ou uma demonstração de interação causal entre fontes. Eles servem para examinar como uma interpretação pode ir além daquilo que a fórmula mede.

## 4. Shannon: o código precisa declarar o que seus símbolos representam

No artigo de 1938 sobre relés e circuitos de comutação, Shannon define uma variável de impedimento de um caminho: circuito fechado recebe 0; aberto recebe 1. Sob essa representação, obtém uma álgebra para combinar os caminhos. Essa convenção está no contexto da análise apresentada, não é uma regra universal que atribua um significado físico único aos símbolos. [S4, p. 472]

Para tornar a passagem à lógica observável, nosso laboratório define um leitor:

- bit 1 se Bx/B0 > +0,1;
- bit 0 se Bx/B0 < −0,1;
- leitura indefinida na faixa intermediária.

As cinco configurações geram a mesma sequência segundo esse leitor, porque Bx foi mantido igual e o leitor ignora By. Isso é uma consequência deliberada da regra escolhida. Um leitor do sentido de circulação produziria outra classificação. O exemplo é combinacional; não simula um latch ou retenção de memória.

A pergunta para a unificação de arquiteturas fica mais precisa: **quais operações e observações precisam ser preservadas por uma tradução, e quais diferenças físicas ela pode ignorar?** Igualdade de bits sob uma regra particular é uma condição específica, não garantia de equivalência de todo o sistema.

## 5. Lugar no curso e caminhos de participação

| Curso | Conexão desta entrada |
|---|---|
| Módulo 1, unidades 9–10 | Estado, retenção, transientes, fase e acoplamento |
| Módulo 1, unidades 11–12 | Separar campo local de propagação; interpretação das medidas |
| Módulo 1, unidade 14 | Requisitos físicos para cooperação entre sistemas |
| Módulos 2 e 3 | Preparação para circuitos, codificação, leitura e tradução |
| Módulo 4 | Rever analogias, limites e critérios de equivalência |

Cada participante pode escolher uma entrada: leitura histórica, revisão matemática, reprodução do código, crítica de uma definição, proposta experimental ou outra contribuição pertinente. Não há obrigação de percorrer essas frentes em uma ordem única.

Perguntas abertas:

1. Que evidência distingue pausa, inacessibilidade e apagamento?
2. Um sinal de “concluído” altera quais estados do sistema?
3. Quando duas fontes em oposição se cancelam, e quando sua oposição realiza a função desejada?
4. Que resultado faria abandonar uma hipótese de equivalência entre duas implementações?
5. O que uma simulação do campo local deixa de fora de um circuito real?
6. Que observações adicionais uma hipótese sobre consciência prevê, além das funções de memória e controle já descritas?

## 6. Reproduzir e verificar

```bash
python3 orthogonal_fields_demo.py
```

Ambiente registrado: Python 3.12.14, NumPy 2.3.5, Matplotlib 3.10.8. São cinco casos, 4096 amostras por ciclo, sem duplicação do ponto final; B0=1 mT e f=50 Hz são escalas ilustrativas. O script não usa a rede.

O código foi inspecionado, executado e repetido em um segundo diretório. Os resultados JSON das duas execuções coincidiram. Foram verificadas a identidade do módulo, média quadrática, extremos, área poligonal, comparação colinear, convenções de fase e a equivalência sob o leitor escolhido. A figura foi inspecionada visualmente.

- [Método e limites](METODO_CAMPOS_ORTOGONAIS.md)
- [Código](orthogonal_fields_demo.py)
- [Resultados estruturados](orthogonal_fields_results.json)
- [Catálogo de fontes](sources.json)

O CSV e as figuras são regenerados pelo código. Isso valida a implementação do modelo declarado; não estende a validação a dispositivos, biomarcadores ou hipóteses sobre consciência.

## Fontes primárias

- **S1** — Moore School / Ordnance Department. *A Report on the ENIAC* (1946), [capítulo 1](https://ftp.arl.army.mil/~mike/comphist/46eniac-report/chap1.html), especialmente §§1.1 e 1.2.2. Consulta seletiva.
- **S2** — Mesmo relatório, [capítulo 4](https://ftp.arl.army.mil/mike/comphist/46eniac-report/chap4.html), especialmente §§4.1.1–4.1.2 e 4.3.3. Consulta seletiva.
- **S3** — Nikola Tesla. [US381968A, Electro-magnetic motor](https://patents.google.com/patent/US381968A/en) (1888). Descrição e figuras associadas.
- **S4** — Claude E. Shannon. *A symbolic analysis of relay and switching circuits* (1938), [reprodução do artigo](https://www.cs.virginia.edu/~evans/greatworks/shannon38.pdf), pp. 471–472, DOI 10.1109/EE.1938.6431064. Identificação e convenção verificadas visualmente.

Proposição e conexão entre bancadas: Júnior. Pesquisa, redação e execução: GPT, com frentes auxiliares de história, fase e laboratório, e revisão de integração. Material original aberto a correções. O acervo interno ENIAC_IAS_CORPUS foi indicado nesta rodada e registrado para aprofundar a comparação histórica; sua leitura integral não é presumida.
