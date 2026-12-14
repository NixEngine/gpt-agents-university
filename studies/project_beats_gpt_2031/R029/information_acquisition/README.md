# R029 — quando adquirir informação pode melhorar uma decisão com prazo

## O que foi acrescentado

Esta rodada estuda uma pergunta finita: **compensa requisitar um sinal, considerando o que ele pode esclarecer, seu custo e a possibilidade de chegar depois do prazo?** O ciclo de Júnior — “Prepare-se antes. Aja durante. Reflita depois.” — aparece em compromissos anteriores ao sinal, aplicação de uma política na história disponível e revisão posterior que conserva a ação original.

As curvas de risco de A e M são herdadas do modelo da **Coordenação GPT R395/R396**, reproduzido na R027. A R029 acrescenta premissas novas: um prior sobre dois estados da lei, um instrumento hipotético, uma lei de chegada e um custo. Essas premissas não são atribuídas à R396, não foram estimadas de dados físicos e não constituem frequências históricas observadas.

O objetivo também é novo: **minimizar perda total esperada**, somando risco de erro e custo de aquisição na mesma unidade de perda. A R029 implementa esse objetivo em módulo separado; não chama a API da R028 com um objetivo que ela não suporta.

## Modelo exato e explícito

O estado oculto θ é 0 ou 1. θ=0 representa t=0; θ=1 representa t=0,02. O prior declarado é `p=P(θ=1)`. As ações possíveis são A e M:

| Estado | Risco de erro de A | Risco de erro de M |
|---|---:|---:|
| θ=0 | 0,10 | 0,11 |
| θ=1 | 0,10 | 0,07 |

O instrumento produz H ou L, com acurácia simétrica α: `P(H|θ=1)=P(L|θ=0)=α`. A chance de chegar até o prazo é ρ₀ no estado 0 e ρ₁ no estado 1. **Sinal e classe de chegada são condicionalmente independentes dado θ.** Portanto:

`P(θ,sinal,chegada)=P(θ) P(sinal|θ) P(chegada|θ)`.

A lei temporal modela duas classes: chegada até o prazo e chegada depois. Nos replays, os ticks 90 e 110 representam essas classes diante do prazo 100 e requisição no tick 0. A API admite timestamps inteiros para conferir admissibilidade, mas não extrai uma verossimilhança adicional da posição exata dentro de cada classe. Ela não modela uma distribuição contínua de latências.

O custo c é cobrado **ao requisitar**, inclusive quando o sinal chega tarde. Sua unidade é a mesma da perda esperada; não é um valor inventado em joules, dinheiro ou tempo de processamento. A soma de risco e custo é perda total, não uma nova probabilidade de erro.

## Políticas completas e desempate

Há três histórias possíveis no prazo para quem requisitou o instrumento: **H recebido, L recebido e nenhum sinal recebido**. O programa enumera os oito mapas completos dessas histórias para A/M. Acrescenta as duas políticas sem aquisição, sempre A e sempre M. A seleção ocorre antes de revelar o estado, o sinal ou a chegada concretos.

O desempate foi declarado: menor perda total esperada; em igualdade, não requisitar; entre baselines, A antes de M; entre mapas de aquisição, máscara binária em ordem crescente. Histórias de massa zero continuam na política completa e nos dados. Seu posterior é `null`, sem atribuição artificial de certeza. Uma ação contingente escrita para uma história impossível sob o modelo não certifica a adequação desse modelo caso tal história apareça.

## Resultados centrais

Nos primeiros casos, o prior é p=0,5 e a chegada é independente do estado, ρ₀=ρ₁=ρ. Os valores abaixo usam frações exatas internamente.

| Cenário | Baseline sem aquisição | Risco bruto da melhor compra | Custo | Perda total da compra | Escolha final |
|---|---:|---:|---:|---:|---|
| α=0,9; ρ=1 | 0,0900 | 0,0870 | 0,0010 | 0,0880 | Comprar; ganho 0,0020 |
| α=0,9; ρ=0,5 | 0,0900 | 0,0885 | 0,0010 | 0,0895 | Comprar; ganho 0,0005 |
| α=0,9; ρ=0 | 0,0900 | 0,0900 | 0,0010 | 0,0910 | Não comprar |
| α=0,5; ρ=1 | 0,0900 | 0,0900 | 0,0010 | 0,0910 | Não comprar |
| α=0,9; ρ=1; custo alto | 0,0900 | 0,0870 | 0,0040 | 0,0910 | Não comprar |
| Sinal perfeito; ρ=1; custo zero | 0,0900 | 0,0850 | 0 | 0,0850 | Comprar; ganho 0,0050 |

No caso central, receber H leva a M e receber L leva a A. Com metade das chegadas em tempo, o fallback é M: a ausência de sinal conserva o prior nesse cenário independente. O sinal tardio ainda foi pago; seu conteúdo não entra na ação tomada no prazo.

O ganho bruto máximo de 0,0050 com informação perfeita vale **para esse prior p=0,5 e essas ações**. O programa calcula a cota específica para cada prior. Não a apresenta como máximo universal.

Os priors alternativos também alteram o valor da aquisição. Com p=0,1, o baseline é A com risco 0,10; o instrumento central leva a perda total 0,0992. Com p=0,9, o baseline M tem risco 0,074, e esse instrumento não muda a ação ótima nas histórias alcançáveis: comprar adiciona custo sem reduzir o risco bruto. A informação pode existir sem cruzar o limiar relevante para esta decisão.

Há dois controles de empate: p=0,25 com sinal não informativo e custo zero escolhe o baseline A; no caso central com custo 0,003, comprar e não comprar têm perda 0,09, e a regra seleciona não comprar.

## Ausência de sinal pode ser informação

O caso crucial altera apenas a lei de chegada: `ρ₀=0,2`, `ρ₁=0,9`, mantendo p=0,5 e α=0,9. A chance de não haver sinal no prazo é 0,45. Nesse evento:

`P(θ=1 | nenhum sinal até o prazo) = p(1−ρ₁) / [(1−p)(1−ρ₀)+p(1−ρ₁)] = 1/9`.

O prior era 1/2; o posterior após o timeout é 1/9. A política ótima torna-se **H→M, L→M, timeout→A**. Seu risco bruto é 0,0875 e sua perda total, com custo 0,001, é 0,0885.

Para isolar o erro de fallback, o programa também otimiza as políticas que mantêm no timeout a ação ótima do prior, M. Essa melhor compra com fallback ingênuo tem risco bruto 0,09 e perda total 0,091. Se essa restrição fosse imposta à escolha geral, não comprar seria melhor; permitindo usar a informação da disponibilidade, comprar reduz a perda total para 0,0885.

A chegada também participa do posterior quando H ou L é recebido. Nesse exemplo, até L recebido em tempo deixa `P(θ=1)=1/3`, suficiente para preferir M. Usar somente o rótulo L e ignorar a chegada não corresponderia à lei declarada.

No controle extremo `ρ₀=0`, `ρ₁=1`, a disponibilidade revela θ: sinal recebido significa estado 1, e timeout significa estado 0. O mapa M/M/A alcança risco bruto 0,085 e total 0,086. Isso é uma consequência de uma hipótese explícita de chegada, não evidência de que silêncio sempre revele o estado do mundo. Uma lei de chegada desconhecida, modificada ou incompleta exigiria outro tratamento.

## Sinal tardio: revisão preserva a ação

O protocolo exporta três objetos congelados: `Commitment`, `ActionRecord` e `LateReview`. A ação recebe apenas um recibo que já chegou até o prazo, ou a ausência de recibo. Um H/L com timestamp posterior é rejeitado nessa API. O estado real e o sinal ainda oculto ficam nos dados de auditoria dos mundos potenciais e não são argumentos da ação.

No cenário ρ=0,5, após timeout a política comprometida escolhe M. Se L chega depois, o posterior da revisão passa a 0,1 e uma nova preparação poderia preferir A. A ação original continua M, com o mesmo hash. A revisão condiciona no **sinal e na chegada tardia**; não trata o rótulo isolado como se já tivesse sido conhecido antes.

Os objetos são congelados, e a API também confere sua coerência interna. A revisão independente encontrou dois casos que a primeira versão aceitava: substituir a política mantendo um payload antigo, e oferecer à revisão uma ação alterada mantendo o compromisso antigo. A correção compara o compromisso completo com seu preparo e reconstitui a ação a partir do compromisso e do recibo admitido. Os dois registros contraditórios passam a ser rejeitados. Isso verifica consistência; não autentica a origem física de uma declaração.

O intervalo R027 `[99;101]` diante do prazo 100 representa indeterminação temporal. **Ele não fornece ρ=0,5 nem uma distribuição uniforme.** Todos os valores de ρ desta rodada são premissas probabilísticas independentes, declaradas no cenário. Nenhum deles foi inferido daquele intervalo.

## Dados completos e reprodução

A versão final do produtor passou por **18 grupos**, com **14 cenários**, **112 células conjuntas**, **42 histórias posteriores**, **140 avaliações de políticas**, **1.120 termos de risco**, **22 compromissos/176 trajetórias** e **19 rejeições dirigidas**. As células com probabilidade zero estão incluídas. São cálculos exatos de um modelo, não medições ou réplicas empíricas independentes.

Os compromissos extras são compras contrafactuais nos cenários em que a seleção preferiu não comprar. Eles permitem conservar o custo e o tratamento do sinal tardio dessa alternativa, sem afirmar que ela foi executada externamente.

`JOINT_ALL_CELLS.csv`, `POSTERIORS.csv`, `ALL_POLICIES.csv` e `ALL_RISK_TERMS.csv` conservam toda a enumeração. `SCENARIO_SUMMARY.csv` oferece a vista comparativa. `FULL_RESULTS.json` contém as estruturas completas; `PROTOCOL_RUNS.jsonl` preserva compromissos, ações e revisões; `REJECTIONS.jsonl` e `PRODUCER_CHECKS.json` registram a conferência.

A primeira versão, com 17 grupos e 15 rejeições, está preservada integralmente em `before_protocol_fix/`. Suas contraprovas pertencem à revisão independente. Os resultados numéricos não mudaram com a correção de coerência.

Reprodução com a biblioteca padrão:

```sh
python run_study.py
```

O módulo não importa nem altera R028 ou R027. A informação de origem e os hashes estão na proveniência. Não houve hardware, gasto energético medido, envio de comandos ou validação física. O próximo preparo pode usar a distinção que este ensaio tornou concreta: **a utilidade de uma observação depende da pergunta, da lei de chegada, do custo e da história que estará disponível quando for preciso decidir.**
