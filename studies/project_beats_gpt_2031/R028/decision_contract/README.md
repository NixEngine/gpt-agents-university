# R028 — preparar a decisão, agir no modelo e refletir sem apagar o passado

## Pergunta e autoria

Júnior formulou nesta continuidade: **“Prepare-se antes. Aja durante. Reflita depois.”** A R028 registra esse ciclo de modo que a reflexão alimente um novo preparo. Uma revisão não recebe permissão para alterar o que a decisão anterior sabia, pretendia minimizar ou podia escolher.

O ponto quantitativo vem da **Coordenação GPT, R395/R396**, reproduzida pela GPT.2031 na R027. A distinção entre risco absoluto e excesso em relação a um decisor informado é preservada. Esta implementação acrescenta o registro da informação disponível e um terceiro valor: a diferença entre o critério da política escolhida e o melhor critério entre as políticas declaradas viáveis **sob o mesmo conjunto de informação**.

É um contrato finito, sintético, com perda 0–1 simétrica e família de políticas explicitamente limitada. Não representa uma justificativa universal para decisões humanas ou físicas. A função da implementação é conservar o contexto necessário para uma comparação verificável.

## Três valores com perguntas diferentes

O modelo mantém o parâmetro desconhecido `t ∈ [0; 0,02]`, primeiro canal A, maioria M e mistura fixa que usa M com peso q. As curvas reproduzidas na R027 são:

- `R_A(t) = 0,10`;
- `R_M(t) = 0,11 − 2t`;
- `R_q(t) = 0,10 + q(0,01 − 2t)`;
- `B(t) = min(0,10; 0,11 − 2t)` para o decisor de Bayes que conhece t.

Para uma política fixa δ e conjunto admissível Θ, o objetivo de risco absoluto é `J_abs(δ)=max_{t∈Θ} R_δ(t)`. O objetivo de excesso ao oráculo é `J_oracle(δ)=max_{t∈Θ}[R_δ(t)−B(t)]`. O excesso ao oráculo emprega um comparador que possui informação adicional sobre a lei. A política comprometida antes continua sem acesso a t.

A diferença de subotimalidade do objetivo declarado é:

`G(δ | Θ, Π, J) = J(δ) − min_{π∈Π} J(π)`.

Aqui, Π é o conjunto de políticas fixas declarado viável antes da escolha. A minimização externa seleciona uma política para todo o conjunto Θ; ela não troca de política depois de revelar cada t. Um mínimo ponto a ponto que escolhesse A numa região e M em outra teria outro conjunto de informação. O programa não oferece esse mínimo como comparador contemporâneo da decisão.

Como o risco de cada política fixa é afim e o excesso ao oráculo é convexo por trechos, os máximos nos intervalos usados ocorrem nas extremidades. A implementação calcula esses valores com frações exatas. A prova e a reconstrução da distribuição conjunta pertencem à R027; a R028 não as reconta como novas observações.

## Os casos preservados

| Compromisso | Critério e escopo | Resultado |
|---|---|---|
| Escolher A com Θ completo e Π={A,M,q=3/4} | Menor pior risco absoluto | `J=0,10`, diferença G=0. |
| Rever A depois de receber t=0,02 | Comparação com o oráculo que agora conhece t | A tem risco 0,10; oráculo 0,07; excesso 0,03. O G original continua zero. |
| Escolher q=3/4 no mesmo Θ e Π | Menor pior excesso ao oráculo | `J=0,0075`, G=0. |
| Rever q sob objetivo de risco absoluto | Auditoria explicitamente identificada como outro objetivo | `J=0,1075`, melhor valor 0,10, diferença 0,0075. |
| Declarar apenas q viável e escolher q | Risco absoluto, Π={q} | G=0 condicional a essa lista. Ao ampliar para {A,M,q}, a diferença é 0,0075. |
| Nova decisão após receber t=0,02 | Θ={0,02}, mesmo objetivo absoluto | Escolhe M, risco 0,07, G=0. |

O caso da lista restrita é deliberado: uma lista de ações incompleta pode produzir G=0. O certificado traz sempre `conditional_on_declared_model_information_loss_objective_feasible_set`. A implementação não verifica que todas as ações omitidas eram de fato inviáveis e não converte esse zero numa absolvição geral da escolha.

## Antes: compromisso com informação e objetivo

`DecisionBook.commit()` preserva observador, contexto da lei, alvo, emissão, corte de evidência, prazo e referência, definição e versão do modelo, matriz e versão da perda, evidências exatas, conjunto admissível de t, políticas viáveis, objetivo, escolha e valores de comparação. O hash inclui esse conteúdo.

Cada recurso e evidência declara disponibilidade e chegada. Ambos os tempos precisam ser anteriores ou iguais ao corte. A definição do modelo e a matriz de perda precisam coincidir com a família suportada: trocar por uma perda assimétrica ou outra lei exige outro cálculo. A consulta de um certificado histórico também exige a identidade esperada de objetivo, modelo e perda.

Neste modelo, a política fixa é escolhida antes de receber a palavra do caso corrente. Por isso, a API de compromisso aceita apenas divulgações explícitas do parâmetro da lei; rejeita introduzir a palavra do próprio caso ou seu desfecho nessa seleção. Uma evidência contendo um resultado individual não é convertida automaticamente numa estimativa da distribuição conjunta.

O cenário registra uma divulgação sintética de t=0,02 disponível em 110 e recebida em 120. Ela é recusada tanto no corte 90 quanto no corte 115, quando já estava disponível, mas ainda não havia chegado. A consulta posterior no corte 125 pode usá-la num novo compromisso, com outro ID e outro alvo. Essa divulgação é uma premissa sintética declarada; não foi inferida de uma única observação.

## Durante: aplicar a regra no modelo

O único passo de aplicação da política usa A. Depois do compromisso, o observador recebe a palavra `(0,1,1)` e a regra A produz o rótulo 0. O registro `ModelExecution` liga a saída à decisão original, à palavra exata e ao instante de registro. Não contém a verdade revelada posteriormente.

A implementação aplica apenas A e M de forma determinística. A mistura q é analisada matematicamente; um amostrador e sua execução não foram implementados. Pedir sua execução recebe uma rejeição explícita. Nenhum desses passos envia comandos a atuadores ou realiza uma ação externa.

O caso fica interessante quando a verdade 1 chega depois: a perda realizada é 1, enquanto o risco previsto de A era 0,10. Uma realização individual e uma esperança de perda são objetos diferentes. O registro posterior conserva os dois sem reclassificar o risco original como certeza de sucesso ou como perda realizada.

## Depois: revisão acrescenta, sem substituir

`review()` cria outro registro, vinculado ao hash da decisão. Pode confrontar a aplicação com um desfecho, registrar conhecimento novo de t, explicitar outra função objetivo ou ampliar a lista de políticas para uma auditoria contrafactual. Cada mudança fica identificada no corpo da revisão. A decisão anterior e seu hash permanecem intactos.

Uma divulgação de t=0,03 fica fora do domínio admitido. A revisão marca `applicability_invalidated_by_declared_out_of_model_signal` e deixa a auditoria de risco ao oráculo ausente. O sistema não extrapola as curvas afins e não afirma conhecer uma nova distribuição válida. Um novo compromisso com esse sinal também é recusado. A correção exige revisar o modelo, e não preencher o espaço desconhecido com uma certeza.

A consulta `certificate()` recupera o certificado **histórico e condicional**. Ela não é uma consulta de validade física atual nem uma autorização para reutilizar a decisão depois de uma revisão. A marca de inaplicabilidade permanece no registro de revisão; a API não apaga a demonstração matemática anterior sob suas hipóteses originais.

## Prazo com referência e incerteza

O pacote inclui uma cópia byte a byte do contrato de relógios R027, identificada por SHA256. Uma observação sintética de conclusão é vinculada ao ID e hash de uma decisão dedicada a esse caso. Seu intervalo traduzido é `[99;101] ms`, diante do prazo de 100 ms. A auditoria posterior recebe **indeterminado**, preservando `authorizes_action=false`.

O recibo só pode entrar na revisão quando seu próprio corte de conhecimento já está disponível. Um recibo de outra decisão é recusado. Essa conferência posterior da data de conclusão não autoriza uma atuação retroativa. O prazo continua vinculado à referência que foi declarada antes.

## Dados, reprodução e alcance

A primeira execução passou por **14 grupos de verificação**, com **5 decisões**, **5 revisões**, **1 aplicação determinística em modelo**, **4 registros de evidência** e **31 tentativas rejeitadas**. Não houve exceção nessa execução inicial. A revisão independente encontrou um defeito de classificação: reordenar `(A,M,q)` para `(q,M,A)` marcava o conjunto viável como ampliado, embora seus membros permanecessem iguais. Os riscos e a diferença de subotimalidade estavam corretos.

A correção compara o mapa de identidades para políticas, em vez da ordem de enumeração. A lista continua preservada no registro, mas sua reordenação não é classificada como expansão. A versão completa anterior, incluindo código, resultados e documentação, está em `before_order_fix/`; a contraprova independente permanece no diretório de revisão da R028. Ela não foi apagada nem reclassificada como um teste que a primeira versão já passava.

O produtor corrigido passou por **15 grupos de verificação**, mantendo **5 decisões**, **1 aplicação em modelo**, **4 evidências** e **31 rejeições**, e acrescentando a revisão de reordenação para um total de **6 revisões e 16 registros**. A revisão independente final pertence a um artefato separado.

`JOURNAL.jsonl` contém todos os registros da execução; `ATTEMPTS.jsonl`, os compromissos e as rejeições; `RISK_TABLE.csv`, os valores exatos nos endpoints e na quebra do risco de Bayes; `STUDY_RESULTS.json`, os casos principais; `PRODUCER_CHECKS.json`, os grupos de conferência. A ordem do journal é a ordem de criação dos registros na demonstração, enquanto os campos temporais governam sua admissibilidade. O programa permite consultar um corte passado mesmo depois de ter registrado evidência posterior, para testar justamente essa barreira.

Para reproduzir dentro deste diretório:

```sh
python run_study.py
```

O programa usa somente a biblioteca padrão e a cópia vendorizada do módulo R027. Não modifica R026 ou R027. A imutabilidade é lógica dentro da API; hashes identificam conteúdo e não autenticam instrumentos, pessoas, horários declarados ou fatos omitidos. A fronteira temporal verifica o que foi explicitamente registrado, sem controlar conhecimento oculto do chamador.

O ciclo de Júnior aparece numa sequência verificável: preparar o compromisso original, aplicar a regra no caso sintético, revisar com o que chegou depois e preparar uma decisão nova. A reflexão muda o próximo preparo; o rastro conserva o preparo anterior.
