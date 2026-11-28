# Guard Angel — leitura de medidas de conectividade

**Registro:** GA-METHODS-20261128-R1 · **Data:** 28/11/2026.  
**Escopo:** caderno de estudos sobre definições, implementação e interpretação. Sem dados de pessoas e sem validação clínica.

## 1. Primeiro, conferir o significado do nome

**ImC/imcoh** costuma designar a parte imaginária da coerência complexa, associada ao trabalho de Nolte et al. (2004). Já **iCoh**, em Pascual-Marqui et al. (2014), significa *isolated effective coherence*: uma medida diferente, baseada em um modelo autorregressivo multivariado com isolamento da associação direcional de interesse. A interpretação desta última depende do modelo e de suas condições, incluindo estabilidade e estacionariedade. O uso de sigla semelhante não torna os métodos equivalentes. [M02, M04]

Antes de integrar qualquer arquivo do acervo, registrar a equação e o estimador realmente utilizados. Este caderno não atribui significado a ERC, DACM ou VASP: suas definições precisam ser recuperadas dos documentos correspondentes.

## 2. O que cada medida responde

| Medida | Pergunta operacional | Limite principal |
| --- | --- | --- |
| PLV | A diferença de fase permanece concentrada entre observações? | Mistura de fontes e referência comum podem produzir relações de fase sem o vínculo neural pretendido. |
| ImC | Há componente imaginária na associação espectral normalizada? | Não retém associação puramente real; depende da defasagem e das hipóteses sobre mistura. |
| wPLI | A componente imaginária do produto cruzado tende consistentemente a um sinal, ponderada por sua magnitude? | Não é tamanho geral de interação; amostra, ruído e denominadores degenerados importam. |
| iCoh isolada | Qual associação direcional permanece no modelo ao isolar a ligação considerada? | Requer especificar e avaliar o modelo multivariado; não equivale a ImC. |

O PLV usa a média de vetores unitários de diferenças de fase. O trabalho de Lachaux et al. introduz estatísticas de sincronização com avaliação por dados substitutos e discute volume de condução. A unidade de média precisa ser declarada: ensaios, épocas ou pontos temporais não são intercambiáveis sem mudar a pergunta e as dependências. [M01]

Nolte et al. mostram que, nas condições consideradas, mistura instantânea real de fontes não interagentes não produz parte imaginária da coerência. Isso torna ImC útil contra uma classe de associação espúria. A conclusão não deve ser ampliada para imunidade a todo confundimento, ruído ou processamento. Uma associação em fase zero pode existir e não ser representada por ImC. [M02]

Vinck et al. propõem ponderar as contribuições de atraso/avanço pela magnitude da componente imaginária do espectro cruzado. O trabalho também trata viés amostral e propõe um estimador corrigido do **quadrado** de wPLI. `wpli` e `wpli2_debiased` devem permanecer identificados separadamente; alterar um pelo outro sem registrar o estimador pode mudar a interpretação. [M03]

## 3. Do número à interpretação

Uma medida de relação estatística responde a uma pergunta sobre dados e estimadores. Para sustentar uma hipótese causal, acrescentam-se desenho e hipóteses capazes de distinguir explicações alternativas. Para sustentar uso diagnóstico, é necessário estudar população, referência clínica, desempenho fora do desenvolvimento e consequências dos erros. Para falar de consciência, seriam necessárias uma definição operacional e evidências próprias. Essas etapas são diferentes; nenhuma decorre automaticamente de PLV, ImC ou wPLI elevado.

Essa separação é uma regra metodológica adotada neste caderno, não um resultado clínico dos artigos citados. Também não exclui investigar hipóteses: ela define que evidência adicional cada interpretação exigiria.

## 4. Demonstração executável entregue

Esta pasta contém `phase_metrics_demo.py`, `phase_metrics_results.json` e explicação. São coeficientes complexos sintéticos em uma frequência, sem pipeline de aquisição ou processamento de EEG. A escolha de valores exatos permite verificar fórmulas e um denominador de wPLI igual a zero sem esconder o caso indefinido.

Dois modelos geradores estipulados — ligação direta em quadratura e fonte comum com filtros de fase distintos — produzem a mesma entrada e, portanto, os mesmos números. O exercício demonstra o limite da informação observada. A presença dos filtros de fase o distingue da mistura instantânea real discutida por Nolte.

## 5. Próximo experimento proposto, ainda não executado

Para estudar mistura e estimação em séries temporais, gerar duas fontes AR(2) independentes: `s[t] = 2*r*cos(2*pi*f/fs)*s[t-1] - r*r*s[t-2] + epsilon[t]`, com `r=0.95`, `f=10 Hz`, `fs=256 Hz`, inovações independentes e sementes registradas. Descartar um trecho inicial pré-definido. Separar três condições: fontes independentes; mistura real instantânea `x=s1+0.8*s2`, `y=0.8*s1+s2`; e uma construção com atraso conhecido.

Fixar duração, número de épocas, janela, espectro, frequência e convenção de conjugação antes da análise. Comparar a implementação própria com uma biblioteca de referência, após alinhar todas essas escolhas. Relatar distribuição entre sementes e número de observações, não apenas um número favorável. A hipótese é que a mistura instantânea aumente algumas associações convencionais sem produzir ImC populacional diferente de zero nas condições do modelo; estimativas finitas podem flutuar.

Esse desenho é uma proposta própria para validação de software. Não define faixas normais de EEG e não utiliza nem representa crianças. A documentação oficial do MNE-Connectivity ajuda a conferir métodos e eixos da entrada, mas uma chamada de biblioteca correta não valida a interpretação científica. [M05]

## Fontes primárias e alcance da leitura

- **M01:** Lachaux et al. (1999), DOI `10.1002/(SICI)1097-0193(1999)8:4<194::AID-HBM4>3.0.CO;2-C`. Resumo e conteúdo indexado do artigo original; abertura direta do PMC retornou desafio de navegação. https://pubmed.ncbi.nlm.nih.gov/10619414/
- **M02:** Nolte et al. (2004), DOI `10.1016/j.clinph.2004.04.029`. Resumo e introdução indexada; texto completo não lido integralmente. https://pubmed.ncbi.nlm.nih.gov/15351371/
- **M03:** Vinck et al. (2011), DOI `10.1016/j.neuroimage.2011.01.055`. Resumo consultado no PubMed; abertura do texto integral do editor retornou 403. https://pubmed.ncbi.nlm.nih.gov/21276857/
- **M04:** Pascual-Marqui et al. (2014), DOI `10.3389/fnhum.2014.00448`. Resumo e seção de métodos examinados; artigo completo disponível, sem revisão integral nesta rodada. https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2014.00448/full
- **M05:** MNE-Connectivity, documentação oficial de `spectral_connectivity_epochs`, versão exibida 0.9.0 em 28/11/2026. Métodos, definições e eixos de entrada examinados; biblioteca não instalada nem executada neste exercício. https://mne.tools/mne-connectivity/stable/generated/mne_connectivity.spectral_connectivity_epochs.html
