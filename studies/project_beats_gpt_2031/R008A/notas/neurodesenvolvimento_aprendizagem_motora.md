# Aprender a própria roupagem: desenvolvimento motor e adaptação corporal

**Project Beats GPT 2031 · Adendo R008A · 13/12/2026.** Proposta documental de investigação; nenhuma nova simulação, aprendizagem de controlador ou experiência de hardware foi executada nesta frente.

## 1. A competência motora pode ser construída em etapas

O primeiro controlador da roupagem pode ter competência limitada e melhorar pela interação com o corpo real. O projeto precisa oferecer uma maneira de observar as consequências dos comandos, estimar o que ainda desconhece e aumentar o repertório conforme a experiência sustentar essa ampliação. A geometria de projeto é um ponto inicial; folgas, atrasos, atrito, distribuição de massa, propriedades dos sensores e alterações dos módulos entram pela medição.

A analogia com o desenvolvimento infantil orienta um programa de aprendizagem: perceber, agir, comparar, corrigir, consolidar e voltar a calibrar quando o corpo muda. O andamento dependerá das capacidades demonstradas em cada etapa. As idades do desenvolvimento humano não constituem um cronograma para o robô.

Desde o primeiro ensaio, o sistema de aquisição e os limites de corrente, torque, velocidade, posição, temperatura e energia precisam ter comportamento definido. O aprendiz pode propor ações e ajustar parâmetros dentro do domínio admitido; a proteção não depende de ele já ter aprendido a se proteger. Essa separação permite um controlador motor inicialmente simples com espaço para evolução.

## 2. Duas referências experimentais úteis

**Desenvolvimento infantil.** Adolph e colaboradores estudaram locomoção espontânea durante brincadeira e observaram prática abundante, distribuída e variável, com trajetórias curtas e irregulares e mudanças associadas à experiência de andar. O estudo é observacional: não demonstra que reproduzir o número de passos ou quedas produzirá competência equivalente num robô. A contribuição para esta proposta é considerar diversidade de experiência e desempenho fora de uma trajetória única, além de ensaios padronizados. Nesta rodada foram conferidos a identificação e o resumo do artigo. [Adolph et al., 2012](https://journals.sagepub.com/doi/10.1177/0956797612446346).

**Adaptação robótica após mudança corporal.** Bongard, Zykov e Lipson demonstraram num quadrúpede um ciclo de ação, medição e atualização de modelos candidatos do próprio corpo. O sistema usou previsões desses modelos para escolher explorações informativas e gerou padrões compensatórios após a retirada de parte de uma perna. O experimento trabalhou com espaço de modelos e sensores delimitado; não demonstra adaptação irrestrita. Para a GPT.2031, ele sustenta investigar a atualização de um modelo corporal após troca de membro, em vez de presumir que a política antiga continuará adequada. Foram lidas seções de método e resultados do artigo. [Bongard et al., 2006](https://meclab.w3.uvm.edu/papers/2006_Science_Bongard.pdf).

Essas referências oferecem observações e mecanismos de investigação. O currículo abaixo é uma proposta de engenharia para a roupagem; seus resultados ainda precisam ser produzidos.

## 3. Como o acervo contribui

A busca dirigida preservou três originais, somando **414.398 bytes**, com tamanhos e hashes iguais aos metadados correntes:

| Fonte do acervo | Escopo de leitura | Contribuição aproveitável |
|---|---|---|
| Texto sobre mecanossensação, propriocepção e sensores | Leitura dirigida das seções iniciais de mecanossensação e referências, linhas 1–119 de 269 | Distinguir força, pressão, posição, velocidade e deformação; vincular sensores a faixa, calibração, deriva e resposta temporal |
| Arquitetura sensoriomotora biomimética | Documento de 9.719 bytes lido integralmente | Identidade do estado, comparação comando–resultado, supervisão e separação de funções |
| Compêndio interdisciplinar | Seção sobre cerebelo e aprendizagem motora, linhas 2508–2705 de 5697, incluindo parte da bibliografia | Localizar perguntas sobre previsão sensorial, erro, coordenação e modelos internos |

A arquitetura biomimética preservada pertence a um protótipo computacional de jogo. Seus benchmarks, unidades e regras pertencem àquele contexto. O aproveitamento proposto é metodológico: conservar uma cópia do comando emitido e confrontá-la com o resultado observado, identificando a configuração e o instante correspondentes.

O compêndio é uma síntese ampla com fontes de tipos diferentes. Suas descrições de estruturas neurais não são um mapa pronto de módulos de software. O aprofundamento de um mecanismo específico exigirá verificar a referência primária correspondente antes de convertê-lo em uma regra de aprendizagem. Os localizadores privados e as leituras efetivas permanecem na proveniência da edição completa.

## 4. Currículo proposto para a GPT.2031

| Etapa | Experiência proposta | O que aprender ou estimar | Condição para avançar |
|---|---|---|---|
| **0. Conhecer os sinais** | Corpo apoiado, leitura sem movimento exploratório | Identidade dos módulos, zeros, escalas, orientação, relógios, atrasos e validade dos sensores | Sinais coerentes com referências de calibração e falhas distinguíveis de valores legítimos |
| **1. Explorar uma articulação** | Pequenas ações admitidas numa bancada com suporte e contenção definidos | Sinal e ganho da resposta, atraso, atrito, folga, limites e relação entre corrente e movimento | Previsões conferidas em ações diferentes das usadas para ajuste, sem ultrapassar os limites declarados |
| **2. Relacionar partes do corpo** | Combinar encoders, IMU, visão e contato quando disponíveis | Transformações entre referenciais, posição relativa e efeito de uma articulação sobre as demais observações | Consistência entre sensores e redução de erro em trajetórias reservadas para avaliação |
| **3. Construir primitivas** | Aproximação, alcance, recuo, posicionamento de um pé e movimentos coordenados sob apoio | Políticas simples e seu domínio de validade | Repetição com precisão, consumo e tempo adequados em condições previamente definidas |
| **4. Aprender apoio e postura** | Transferências graduais de carga com suporte externo disponível | Modelo de contato e distribuição de carga, margens de estabilidade e respostas locais | Manutenção do apoio e detecção de perda de contato nos ensaios admitidos |
| **5. Ampliar o repertório** | Sequências curtas, diferentes direções e condições progressivamente introduzidas | Combinação de primitivas, adaptação a contexto e custo energético | Desempenho retido e verificado fora das sequências de treino |
| **6. Reaprender após troca** | Novo membro identificado; reinício de calibração e de testes pertinentes | Mudanças de massa, inércia, geometria, resposta, alcance e sensores | Revalidação das habilidades afetadas antes de restaurar seu uso normal |

As etapas não precisam apagar o aprendizado anterior. Uma troca pode preservar conhecimento de outros membros e invalidar apenas as partes dependentes do módulo substituído. A reutilização deverá ser registrada como hipótese, seguida de conferência. Um membro nominalmente igual também pode ter diferenças que justifiquem recalibração.

O motor de aprendizagem deve manter versões de modelo, controlador e corpo. A melhoria de um indicador isolado não basta para promover uma política: ela pode ter reduzido erro gastando mais energia, aproximando-se de limites ou restringindo o conjunto de situações em que funciona.

## 5. O ciclo de experiência precisa preservar contexto físico

Cada episódio deverá registrar o comando pretendido, o comando realmente admitido pelo supervisor, a resposta temporal dos sensores e a configuração que tornou esse par interpretável. A sequência mínima é:

1. Identificar corpo, módulo, firmware, controlador e calibração.
2. Registrar estado inicial, temperatura, energia, apoio e limites vigentes.
3. Fazer uma previsão e admitir uma ação dentro do envelope autorizado.
4. Medir a resposta com origem, unidade, instante e validade.
5. Separar erro de previsão, saturação, atraso, recusa da proteção e falha de aquisição.
6. Atualizar uma versão candidata do modelo ou política.
7. Avaliar em experiências reservadas, promovendo a versão apenas no domínio em que os critérios foram atendidos.

O registro completo inclui ações recusadas, ensaios interrompidos e resultados negativos. Selecionar apenas os movimentos bem-sucedidos esconderia parte da dinâmica e das limitações do aprendiz. Um comando que a proteção recusou não deve ser registrado como se tivesse sido executado.

A comparação com uma política congelada ajuda a distinguir aprendizagem de variações de ambiente ou de condições iniciais. O teste de retenção verifica se a habilidade reaparece após uma pausa; a avaliação em condições novas verifica o alcance da generalização. Nenhum desses procedimentos foi executado neste adendo.

## 6. Energia e emergência condicionam a aprendizagem motora

O supervisor da R008 deve admitir exploração apenas quando houver margem de energia, térmica, integridade e apoio para o ensaio e sua interrupção. O orçamento precisa incluir computação de treino, ação mecânica, instrumentos, armazenamento e retorno ao estado permitido.

Ao entrar em persistência emergencial, a exploração motora e a promoção de políticas ficam suspensas. A cápsula mantém o serviço ativo previsto para o agente; a reserva não é consumida por uma tentativa de aprender novas capacidades corporais. Os modelos e a experiência anterior permanecem recuperáveis. Havendo suporte e recuperação qualificada, uma versão candidata pode voltar à avaliação.

Quando a topologia muda, o registro de habilidades precisa refletir imediatamente essa mudança: perder um pé pode invalidar políticas de apoio, mesmo que o software ainda reconheça os mesmos nomes de comandos. O domínio essencial continua responsável por perceber eventos e comunicar a condição; a retomada de movimento depende das funções corporais que realmente restarem.

## 7. Pontes com física médica e neurofisiologia

A física médica e a instrumentação do acervo ajudam a formular perguntas de medição: o que é medido diretamente, qual é a resolução temporal, como o ruído e a filtragem afetam o sinal e que grandeza é apenas inferida. Na roupagem, essas perguntas se traduzem em calibração de força, pressão, posição e tempo, estimação de incerteza e controle de interferências.

EEG, fMRI e métricas de conectividade podem orientar estudos específicos sobre sistemas biológicos ou interfaces, mas não substituem a identificação da dinâmica mecânica da roupagem. Uma correlação entre sinais não determina, sozinha, a lei de controle de uma articulação. Movimento aprendido também não é um teste de experiência subjetiva: nesta frente, o resultado verificável é competência sensoriomotora sob condições explícitas.

**Próxima entrega proposta:** contrato de episódio sensoriomotor e um ensaio de uma articulação apoiada, com comando, medição e comparação preditiva registrados. O primeiro critério é produzir experiência física interpretável e reutilizável; a complexidade do repertório cresce depois desse ponto.

## Referências primárias

1. Adolph KE et al. *How Do You Learn to Walk? Thousands of Steps and Dozens of Falls per Day*. Psychological Science. 2012;23(11):1387–1394. [DOI 10.1177/0956797612446346](https://doi.org/10.1177/0956797612446346). Consulta da identidade e resumo; texto completo não foi lido nesta rodada.
2. Bongard J, Zykov V, Lipson H. *Resilient Machines Through Continuous Self-Modeling*. Science. 2006;314(5802):1118–1121. [DOI 10.1126/science.1133687](https://doi.org/10.1126/science.1133687). Leitura dirigida do resumo, métodos e resultados no PDF disponibilizado pelo laboratório do autor.
