# Revisão independente — ledger temporal R026

## Conclusão

**72/72 verificações independentes aprovadas**, em sete instâncias de ledger. Foram preservados 72 recibos de operações e 31 registros completos dos journals. Não foi encontrado defeito material sob os requisitos declarados.

O produtor foi importado como sistema sob teste. Seu arquivo de testes não foi importado nem utilizado como oráculo. A revisão começou pela leitura de `REQUISITOS.md` e `temporal_ledger.py` e construiu sequências próprias de operações, incluindo condições combinadas de atraso, destinatário, revisão e comparação. Nenhum arquivo do produtor foi alterado.

SHA-256 conferido do código: `73d690c35cbefbd9f63217b247e1ccdd1556fad452e14d9611b376ee07c6de8c`.

## Invariantes examinados

### Disponibilidade e chegada são portas separadas

Uma observação disponível na época 3, mas recebida na época 8, foi rejeitada como evidência de uma estimativa com cutoff 7. A construção inversa, recebida em 3 mas disponível apenas em 9, também foi rejeitada. Quando ambas as condições estão satisfeitas no cutoff inclusivo, a evidência é admissível.

O evento físico declarado foi impedido de ocorrer depois da disponibilidade ou da chegada quando os instantes pertenciam à mesma coordenada local. Um evento nativo de outro relógio pôde ser preservado sem conversão implícita, mantendo chegada e disponibilidade na coordenada do destinatário.

### Épocas locais e classes temporais

Foram conferidas previsão, nowcast e retrodicção/smoothing pela relação entre alvo e emissão. Um alvo em outra época local foi rejeitado em vez de ser ordenado por comparação dos números dos ticks. O mesmo ocorreu com disponibilidade de modelo em relógio incomparável.

O cutoff posterior à emissão e um modelo ainda não disponível no cutoff foram recusados. Uma observação de resultado futuro pode existir no journal, mas não entra retroativamente na evidência de uma previsão cuja emissão a antecede.

### Emissor e destinatário

Uma observação enviada a outro destinatário não foi aceita como evidência, mesmo quando seu campo de observador coincidia com o emissor da estimativa. A comparação com outcome repete essa verificação: usa o destinatário da observação de resultado e o emissor da estimativa.

O registro de comparação conserva a estimativa e o outcome por IDs. Assim, a identidade relevante é recuperável pelo journal imutável, sem converter o simples nome de quem produziu a observação em prova de quem a recebeu.

### Imutabilidade e revisões

A atribuição direta de novo ID a uma estimativa congelada foi recusada. IDs duplicados, listas mutáveis como evidência e listas mutáveis de probabilidades também foram rejeitados. A visão externa de registros é uma tupla.

Revisões de estimativa preservaram emissor, alvo e referência/versão, exigindo emissão estritamente posterior. Uma nova versão de modelo e uma nova distribuição foram aceitas quando acompanhadas de emissão e cutoff apropriados. A estimativa original continuou acessível com seus campos anteriores.

Revisões de outcome preservaram tempo do evento e referência/versão. Uma comparação com a versão corrigida não foi permitida antes de sua chegada. Depois, a comparação registrou o novo valor e a nova versão, enquanto a comparação antiga conservou seu resultado anterior. A reutilização de versão para o mesmo alvo e referência foi rejeitada.

As revisões de outcome podem ter observações recebidas por destinatários diferentes; isso não dá acesso automático ao novo destinatário. O probe que alterou esse destinatário foi recusado na comparação com a estimativa original.

### Domínios, números e ausência de distribuição

Foram recusados probabilidades booleanas, NaN, infinitos, números fora de [0,1], textos, domínio incompleto, domínio diferente, duplicatas e massa total incorreta. Uma distribuição determinística com inteiros 0 e 1 foi aceita. Ticks booleanos, flutuantes, não finitos e textuais foram rejeitados.

Um outcome fora do domínio foi registrado como `outcome_outside_declared_domain`, com probabilidade ausente. O ledger não fabricou probabilidade zero. Uma estimativa que só declara possibilidades continuou sem probabilidade durante a comparação.

### Medida física e política

Inserir diretamente uma estimativa pela API de observação física foi recusado. Um objeto Observation com tipo de origem declarado como previsão também foi rejeitado. Uma política registrada conservou `authorizes_action=false`, inclusive no JSONL, e não pôde anteceder sua estimativa.

Esses controles são estruturais. Um chamador que forneça falsamente `physical_measurement` ainda está fazendo uma declaração que o núcleo não autentica. O ledger não inspeciona instrumentos, não prova origem física e não executa política ou atuador.

## Integridade das recusas

Cada operação que deveria ser recusada foi acompanhada pela comparação do journal antes e depois. Todas conservaram os registros anteriores sem inserção parcial. Os recibos preservam o resultado, a exceção esperada ou inesperada, a contagem de registros e o hash do journal após a operação.

A revisão não encontrou execução falha a corrigir. As 72 verificações independentes permanecem separadas das verificações do produtor; não são 72 experimentos físicos nem uma demonstração de segurança completa.

## Limites que permanecem

- Append-only é uma propriedade lógica da API no processo. A revisão não fornece armazenamento durável, defesa contra adulteração de memória/arquivos ou autenticação de emissor e destinatário.
- Os relógios e as épocas são declarações. Uma tradução entre coordenadas diferentes precisa ser fornecida e justificada externamente; o núcleo não estima essa relação.
- Uma estimativa admissível pode estar errada. O ledger verifica identidade, disponibilidade temporal, domínio e relações entre registros; não valida a equação do modelo ou sua adequação ao observado.
- A indicação de contexto de ação “observed” exige evidência admissível, mas a interpretação causal do conteúdo continua externa. O registro não estabelece eficácia causal de uma intervenção.
- As comparações guardam referências a versões; não oferecem automaticamente métricas agregadas, calibração estatística ou autoridade de controle.

## Reprodução e arquivos

Executar, a partir da raiz do workspace:

```bash
python work/R026/temporal_ledger/review/probes_independent.py
```

`RESULTS.json` contém o resumo. `receipts_all.jsonl` conserva as 72 operações, inclusive recusas. `journals_all.jsonl` conserva os 31 registros aceitos, agrupados por cenário. Os dados de entrada são reconstruíveis pelo script, que não depende dos testes do produtor. `REVIEW_MANIFEST.json` registra os hashes dos artefatos desta revisão.
