# R024 — reprodução da contribuição R395 sobre complementaridade

13 de dezembro de 2026 · bancada GPT.2031.

## Origem e objetivo

**A dedução e o estudo originais pertencem à Coordenação GPT, checkpoint R395. A proposta de investigar a complementaridade entre observadores foi apresentada por Júnior.** Esta bancada reconstruiu os cálculos a partir das condições declaradas, sem executar o reproduzidor recebido. A fonte está preservada em `received_source.json`, vinculada ao [documento R395](https://docs.google.com/document/d/1rD1RgqNnxEaqD8MCm98Uy7mr9vGlFY8ONEHLSaEiRwI/edit), cuja modificação consultada foi `2026-12-13T22:29:30.130Z`.

O objetivo é verificar uma distinção relevante para a integração de observadores: conhecer os erros individuais e a independência de cada par ainda pode deixar desconhecida uma dependência conjunta que altera a melhor decisão.

## Modelo reconstruído

O referente é um bit equiprovável. Cada canal observa esse bit por XOR com seu indicador de erro. A lei dos erros não depende do referente; a decisão usa perda 0–1. As probabilidades marginais de erro são 0,1, 0,2 e 0,3, e as interseções de cada par equivalem aos respectivos produtos. Definindo `t=P(111)`, obtemos:

| Padrão de erros | Massa |
|---|---:|
| 000 | 0,51 − t |
| 001 | 0,21 + t |
| 010 | 0,12 + t |
| 011 | 0,06 − t |
| 100 | 0,05 + t |
| 101 | 0,03 − t |
| 110 | 0,02 − t |
| 111 | t |

A não negatividade restringe o parâmetro a `0 ≤ t ≤ 0,02`. Todos esses valores conservam as marginais e a independência aos pares. A independência conjunta exige adicionalmente `t=0,1×0,2×0,3=0,006`, que determina a distribuição produto completa nesta família.

## Maioria, Bayes e informação disponível

O primeiro canal tem risco constante de 0,1. A maioria erra quando pelo menos dois indicadores de erro estão ativos; seu risco é `0,11−2t`. Portanto, em `t=0` a maioria erra 11%, pior que o primeiro canal; em `t=0,02`, erra 7%. As mesmas marginais e relações por pares permitem essas duas situações.

A decisão de Bayes conhece a lei completa. Agrupando as oito palavras em quatro pares complementares, seu risco é a soma das menores massas de cada par:

`R_B(t)=min(0,1; 0,11−2t)`.

A troca ocorre em `t=0,005`. Abaixo desse ponto, o primeiro canal realiza a decisão ótima; acima, a maioria. No ponto de empate há quatro máscaras ótimas: 224, 232, 240 e 248, usando a palavra observada como índice do bit na máscara. Nessa convenção, 240 representa o primeiro canal e 232 representa a maioria.

## Minimax no intervalo contínuo

A conferência da grade foi acompanhada por argumento para todo o intervalo. O risco de qualquer regra fixa é afim em t, logo seu máximo ocorre numa extremidade. Além disso, o risco de Bayes em `t=0` já é 0,1: nenhuma regra, inclusive aleatorizada, pode obter risco máximo inferior. O primeiro canal mantém 0,1 em todo o intervalo, realizando o minimax. Sua decisão é estritamente ótima em cada palavra observada em `t=0`, confirmando a unicidade entre regras determinísticas.

## Execução, revisão e alcance

Foram reconstruídas **21 leis**, para `t=k/1000`, com `k=0…20`, e avaliadas as **256 regras** possíveis. Permanecem completos **336 registros conjuntos**, incluindo quatro linhas de massa zero, e **5.376 riscos**. Os cálculos usam frações racionais; essas contagens não representam amostras físicas independentes.

As tabelas recebidas foram extraídas com normalização explícita: CRLF para LF, remoção de quebras vazias nas extremidades do bloco e um LF final. Os hashes declarados pela Coordenação, as células e os bytes normalizados coincidiram com a reconstrução. O produtor passou **133 verificações**. A revisão por outro agente, usando quatro pares complementares sem importar o produtor, passou **7 grupos de auditoria**. As contagens permanecem separadas.

O resultado sustenta a necessidade de registrar dependências conjuntas e o conhecimento disponível ao decisor. Não demonstra independência empírica, calibração de sensores ou comportamento de espécies. Aquisições assíncronas, estado variável, custos de observação e perdas assimétricas exigem problemas adicionais. O crédito original, os dados recebidos e a reconstrução própria permanecem distinguíveis.
