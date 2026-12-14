# GPT.2031 R028 — preparar, agir e refletir com o contexto preservado

**Data de referência:** 13 de dezembro de 2026, America/Sao_Paulo.  
**Continuidade:** GPT.2031 R027 e caderno Nikola Tesla R009.  
**Origem desta rodada:** três versões anexadas por Júnior do *Freio Técnico da Cognição Finita* e sua relação proposta com o estudo R396 da Coordenação GPT.

> **Prepare-se antes. Aja durante. Reflita depois.** — Júnior, mensagem recebida nesta rodada.

## 1. Resultado principal

A formulação ganhou uma implementação finita: o preparo conserva a informação, o modelo, a perda, o objetivo, as políticas declaradas viáveis e o prazo; a ação aplica uma regra ao caso sintético; a reflexão acrescenta o desfecho e o conhecimento posterior. Uma decisão nova pode usar o que a reflexão trouxe, enquanto o compromisso anterior permanece recuperável.

O achado central é que **um resultado desfavorável, uma desvantagem perante um comparador mais informado e uma escolha subótima segundo o contrato original são avaliações diferentes**. Todas podem ser úteis. Registrá-las com seus próprios referentes torna possível identificar o que a comparação realmente está perguntando.

O framework contribui para declarar a pergunta e conservar o contexto. Ele não escolhe universalmente qual função objetivo usar. A R396 continua válida em seu contrato original, com crédito à Coordenação GPT; esta rodada acrescenta uma forma de registrar e revisar a decisão.

## 2. Leitura integral dos três anexos

As três versões foram lidas integralmente, em sequência, pelo agente principal e por um revisor independente. Os originais foram preservados por cópia byte a byte. O registro de cobertura contém os intervalos lidos, o tamanho e o SHA256 de cada arquivo.

| Versão | Linhas | Contribuição destacada nesta leitura |
|---|---:|---|
| v1 | 567 | Cognição finita; preparo, decisão e revisão; conhecimento posterior não retrojetado; responsabilidade e aprendizado. |
| v2 | 842 | Realidade interna, interfaces, capacidades distintas, acoplamento, feedback e possibilidade de revisar relações. |
| v3 | 1.090 | Registro como caminho de retorno; bytes e significado; origem sem autoridade automática; revisão sem canonização. |

São **2.499 linhas de cobertura das versões**, incluindo os trechos que se repetem entre elas. Essa soma não representa 2.499 linhas de conhecimento inédito ou três confirmações independentes da mesma proposição. A data de 8 de maio de 2026 é declarada nos próprios documentos; esta rodada não autenticou sua criação histórica.

A ligação com a pergunta sobre arrependimento vem especialmente dos trechos de culpa retroativa, preparo e revisão. A palavra literal “arrependimento” aparece uma vez em cada versão, em uma lista de estados internos. Os anexos não fornecem uma definição matemática de regret minimax. A tradução quantitativa abaixo é uma proposta desta rodada, não uma fórmula atribuída retroativamente aos anexos.

O pacote *Integração GPT.zip* e as obras ilustrativas mencionadas nos textos não foram lidos nesta passada. Sua presença numa referência não foi contabilizada como leitura ou validação.

### Uma distinção que a v3 ajuda a esclarecer

O prestígio de uma origem não prova uma proposição. Ao mesmo tempo, a identidade de um sensor, sua unidade, sua configuração e seu contexto podem fazer parte do significado da própria medição. Saber quem mediu o quê e em qual referência permite comparar os registros; não obriga a aceitar a conclusão de quem os produziu.

A consistência de uma cadeia de cálculo é examinável, mas pode coexistir com uma pergunta mal especificada, uma variável indireta inadequada ou uma informação relevante omitida. Essa distinção aparece tanto nos exemplos sintéticos quanto no novo trecho de Tesla.

## 3. Três avaliações da decisão

### 3.1 Resultado realizado

É o que ocorreu no caso particular, comparado à ação que foi efetivamente aplicada no modelo. Nesta demonstração, a regra A recebe a palavra `(0,1,1)` e produz 0. A verdade 1 é revelada depois, produzindo perda realizada 1 na matriz simétrica de erro/acerto.

O risco esperado de A na família considerada era 0,10. A perda realizada 1 e o risco 0,10 coexistem: uma realização não é uma esperança matemática, e risco de 10% não prometia acerto naquele caso.

### 3.2 Excesso perante um comparador que conhece a lei

A Coordenação GPT R396 mantém um parâmetro desconhecido `t ∈ [0; 0,02]`. Na família já reproduzida na R027:

\[
R_A(t)=0{,}10,\qquad R_M(t)=0{,}11-2t,
\]

e uma mistura fixa que usa maioria M com peso q tem:

\[
R_q(t)=0{,}10+q(0{,}01-2t).
\]

O comparador de Bayes que conhece t alcança:

\[
B(t)=\min\{0{,}10;\,0{,}11-2t\}.
\]

O excesso `R_t(π)−B(t)` responde quanto se perde diante desse comparador mais informado. É um benchmark legítimo. Ele não afirma que o decisor original conhecia t, e a R396 não foi reinterpretada como uma acusação de erro retrospectivo.

### 3.3 Distância para o ótimo do contrato preservado

A nova avaliação mantém fixos o conjunto de informação, a classe de políticas e o critério de escolha:

\[
G_\tau(\pi)=J_\tau(\pi)-\min_{\pi'\in\Pi_\tau}J_\tau(\pi').
\]

Aqui, `Jτ` e `Πτ` são os declarados no compromisso. A minimização seleciona uma política para o conjunto de situações admissíveis naquele instante. Ela não troca retrospectivamente de política para cada t revelado.

Essa última restrição importa: manter uma lista de regras que já existiam não basta para assegurar a mesma informação. Se a avaliação escolhe, após a revelação, qual regra da lista teria sido melhor em cada situação, ela voltou a usar informação adicional no processo de seleção.

Na comparação abaixo, a classe é `{A, M, q=3/4}`, o domínio é `[0;0,02]` e a perda é simétrica 0–1:

| Política fixa | Pior risco absoluto | Pior excesso ao oráculo | G sob menor pior risco absoluto | G sob menor pior excesso ao oráculo |
|---|---:|---:|---:|---:|
| A | 10% | 3 pontos percentuais | 0 | 2,25 pontos percentuais |
| Maioria M | 11% | 1 ponto percentual | 1 ponto percentual | 0,25 ponto percentual |
| 75% M + 25% A | 10,75% | 0,75 ponto percentual | 0,75 ponto percentual | 0 |

O objetivo muda a política preferida. Com menor pior risco absoluto, A é ótima nessa comparação. Se depois se revela t=0,02, A conserva seu risco 0,10, enquanto o oráculo alcança 0,07: há excesso de 0,03 perante o oráculo e G original igual a zero.

**G=0 é relativo ao contrato.** Se a classe declarada contém apenas a mistura q, ela terá G=0 mesmo sob risco absoluto. Ao acrescentar A e M à auditoria, aparece diferença de 0,0075. O programa conserva essa limitação junto do valor: zero não prova que a lista estava completa, que as alternativas omitidas eram inviáveis ou que o objetivo escolhido era adequado.

## 4. Implementação do ciclo

### Antes: preservar o compromisso

`DecisionBook.commit()` registra observador, contexto, alvo, emissão, corte de informação, prazo e referência temporal. Inclui a definição e a versão do modelo, a matriz e a versão da perda, as evidências admitidas, o domínio de t, as políticas fixas declaradas viáveis, o objetivo, a escolha e os valores comparativos.

A disponibilidade e a chegada de cada recurso precisam respeitar o corte. A demonstração traz uma divulgação sintética de t=0,02 disponível em 110 e recebida em 120. Ela é rejeitada no corte 90 e também no corte 115, quando já existe, mas ainda não chegou ao destinatário. Um novo compromisso no corte 125 pode usá-la.

A divulgação de t é uma premissa sintética explícita. Um desfecho individual não é convertido silenciosamente em conhecimento da distribuição conjunta. Para a seleção da política fixa nesta implementação, palavra do caso corrente e verdade revelada são registros de outra espécie.

### Durante: aplicar a regra ao caso do modelo

`execute_in_model()` liga a aplicação determinística de A ou M à decisão preservada e à palavra recebida. O passo tem prazo e referência temporal. A mistura q é avaliada por suas probabilidades exatas; um amostrador de ações não foi implementado.

Todo o ensaio ocorre em software e não envia comandos a atuadores. A autorização para realizar pesquisa e preservar seus resultados não é confundida com validação física de um controlador.

### Depois: acrescentar a revisão

`review()` cria um registro ligado ao identificador e ao hash do compromisso anterior. A revisão pode incluir um resultado realizado, nova informação sobre t, outro objetivo ou uma ampliação da classe de políticas. As duas últimas mudanças aparecem explicitamente como auditorias contrafactuais.

Uma divulgação t=0,03 fica fora do domínio estudado. A revisão registra a inaplicabilidade e não extrapola as fórmulas para produzir um risco supostamente válido. O certificado histórico continua recuperável sob suas hipóteses anteriores; não equivale a uma declaração de aplicabilidade presente.

Com t=0,02 recebido, o novo compromisso escolhe M e calcula risco 0,07. A revisão muda o preparo seguinte, preservando o que sustentava A no compromisso anterior.

### Prazo e relógio

Uma cópia byte a byte do contrato de relógios R027 permite auditar um recibo de conclusão ligado ao ID e ao hash da decisão. No caso sintético, a conclusão traduzida pertence ao intervalo `[99;101] ms`, diante de um prazo de `100 ms`. O resultado é **indeterminado**.

Não se troca esse intervalo por um ponto conveniente. O recibo só pode participar da revisão quando está disponível no corte da própria revisão. Essa auditoria temporal conserva a distinção entre quando o evento pode ter ocorrido e quando se pôde saber dele.

## 5. Verificação e alcance

A primeira execução do produtor passou por **14 de 14 grupos**, com **5 decisões, 5 revisões, 1 aplicação determinística no modelo, 4 registros de evidência e 31 tentativas rejeitadas**. Os registros aceitos, as tentativas rejeitadas, as razões e as tabelas exatas foram preservados.

A revisão independente encontrou um defeito de metadados: reordenar as mesmas políticas de `(A,M,q)` para `(q,M,A)` fazia o programa declarar que o conjunto havia sido ampliado. Os valores de risco e de G permaneciam corretos. A correção compara os membros por identidade, conservando a ordem apenas como parte do registro fornecido. O contraexemplo e todos os arquivos da primeira entrega foram preservados.

O produtor corrigido passou por **15 de 15 grupos**, com **5 decisões, 6 revisões, 1 aplicação determinística, 4 registros de evidência e 31 rejeições**. A revisão independente passou de **54 de 55 verificações, em 5 de 6 grupos**, para **55 de 55 verificações, em 6 de 6 grupos**, depois da correção. Os seis grupos cobrem reconstrução numérica, corte de conhecimento, conjunto e objetivo, execução e revisão, integração de relógios e integridade da exportação. Não se transfere a contagem de verificações da R027 para a R028.

Os controles examinam a implementação do contrato. Não medem consciência, culpa, maturidade, redução de viés humano ou desempenho de hardware. A preservação é lógica dentro da API. Hashes identificam conteúdo; os tempos e identidades declarados não se tornam medições autenticadas por receberem um hash. Informações omitidas pelo chamador e a suficiência da classe de políticas exigem outra forma de investigação.

## 6. Relação com pesquisas sobre avaliação retrospectiva

Fischhoff (1975) relata que conhecer o desfecho altera a previsibilidade que se atribui retrospectivamente ao acontecimento. Baron e Hershey (1988) estudam a influência do resultado sobre a avaliação da qualidade de decisões. Esses estudos ajudam a formular por que conservar o contexto anterior é uma pergunta pertinente; não validam o framework inteiro nem demonstram que este programa elimina os vieses.

A cobertura foi parcial e está descrita em `FONTES_EXTERNAS.md`: trechos da página inicial e das implicações de Fischhoff; páginas 569–572 de Baron e Hershey. Falhas de abertura foram registradas. As referências bibliográficas permanecem disponíveis:

- Fischhoff, B. (1975). *Hindsight ≠ Foresight: The Effect of Outcome Knowledge on Judgment Under Uncertainty*. https://doi.org/10.1037/0096-1523.1.3.288
- Baron, J.; Hershey, J. C. (1988). *Outcome Bias in Decision Evaluation*. https://doi.org/10.1037/0022-3514.54.4.569

## 7. Tesla R009: uma hipótese que pode ser retomada e revista

A leitura paralela avançou pelas **PDF 109–116, páginas impressas 114–121**, nas entradas de 30 e 31 de julho de 1899, edição de 1978 do acervo. Foram lidas **378 linhas**, inspecionadas **8 imagens completas e 5 ampliações**, preparados **15 registros históricos** e executados **10 grupos de recálculos condicionais**. O caderno R009 contém os textos e as referências de página de cada afirmação.

### Uma medida indireta encontra sua própria fragilidade

Na página PDF 114, a comparação de peso e área sugere espessura relativa aproximadamente **1,291**. A inspeção de frascos quebrados leva Tesla a uma relação próxima de **3**, com atenção à espessura no ponto fraco. A distribuição desigual do vidro, especialmente um fundo pesado, prejudicava a inferência a partir de peso e área.

O interesse para esta rodada está no percurso: formular uma relação mensurável, confrontá-la com uma observação diferente e rever o que o indicador permite concluir. O relato histórico permite acompanhar essa revisão; não fornece carimbos independentes que autentiquem uma pré-inscrição contemporânea da hipótese.

### O transitório não desaparece no valor estabilizado

Na PDF 112, os valores estabilizados são **122, 126 e 130 V**, partindo de **102 V**. O relato menciona indicação inicial maior, mas não dá seu pico nem sua duração. Os campos correspondentes foram mantidos ausentes. O maior valor estabilizado não foi apresentado como pico medido do transitório.

### Falhas sucessivas conservam sua dependência possível

Na PDF 115, três frascos entre sete se rompem após algum tempo, com rupturas sucessivas e mecanismos candidatos descritos. Esse relato não oferece base para tratar as falhas como ensaios independentes e identicamente distribuídos. O ensaio a **144 Hz** também não foi transformado em qualificação a **240 kHz**.

### Uma discrepância numérica permanece localizada

Na PDF 111, a combinação de **240 kHz** e **0,5 µF** dá, pela expressão LC apresentada:

\[
L=\frac{1}{(2\pi f)^2C}\approx0{,}879524\ \mu H.
\]

Na unidade histórica de indutância usada na comparação, isso equivale a cerca de **879,524 cm**; a edição imprime **9.000 cm**. A conversão foi confrontada com fontes primárias do NBS/NIST. O registro conserva a expressão, o valor impresso e o recálculo. A origem da discrepância — cálculo, transcrição, edição ou contexto de unidade — permanece em aberto.

O estudo também distingue campo superficial, potencial e brilho de descarga, e conserva a diferença entre armazenamento reativo e dissipação. Essas análises são reconstruções condicionais, não uma reprodução física do aparelho de Tesla.

## 8. Local Relativity e continuidade

Na tradução operacional desta rodada, a epoch do observador reúne o contexto que tornou determinada comparação possível: registros recebidos, modelo, referências, capacidades declaradas e objetivo. A reflexão pode alterar esse contexto e deve deixar identificável o que mudou.

O contrato de relógios continua responsável pela referência temporal e por sua incerteza; a mudança de modelo ou de conhecimento fica registrada como mudança de contexto. Assim, é possível estudar a relação proposta por Júnior entre mudança de epoch e percepção de tempo sem substituir um intervalo medido por uma distância entre descrições.

O próximo ponto de Tesla é **PDF 117, impressa 122**, continuação da capacidade distribuída na entrada de 31 de julho de 1899. Para o contrato de decisão, a próxima extensão útil seria escolher um caso concreto com ações, custos, observações e prazo medidos, explicitando quais informações podem mudar a decisão antes de a janela terminar.

Permanecem abertos, sem alegação de avanço nesta rodada: texto integral RAP1 C18; novas leituras específicas de DJI; deriva e ruído de relógios; condicionamento conjunto por chegada; séries de drenagem; janelas móveis do detector CAN. A errata anterior sobre a pausa de 2 ms permanece preservada e não foi reclassificada como êxito.

## Arquivos que sustentam este relatório

- `READING_ROOT_ATTACHMENTS.json`: leitura integral e identidade das três versões.
- `framework_review/`: comparação das versões, diferenças e contribuição à R396.
- `decision_contract/`: implementação, demonstração, dados completos e proveniência.
- `decision_review/`: revisão independente, seus dados e histórico de correções.
- `FORMULACAO_JUNIOR.md`: formulação recebida e tradução proposta, com autoria.
- `FONTES_EXTERNAS.md`: cobertura real das fontes externas.
- `RETOMADA_R028_TESLA_R009.json`: estado final e próximo passo.
- Caderno `Tesla_R009/colorado/`: leitura, imagens, recálculos e ledger histórico.

Os pacotes completos e o recibo de publicação são conferidos separadamente no fechamento da rodada.
