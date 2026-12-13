# Ledger temporal R026: preservar o que foi observado e quando se estimou

O protótipo mantém o rastro de observações e estimativas sem reescrever uma previsão depois de conhecer seu resultado. Foi construído em Python com a biblioteca padrão a partir de `REQUISITOS.md`, escrito antes da implementação. É um componente abstrato para estudo: não está ligado às classes de controle R025, não aciona equipamentos e não confere autoridade a políticas.

## O que o contrato distingue

Uma observação tem tempo do evento, disponibilidade e chegada. O evento pertence à coordenada do observador de origem; a disponibilidade e a chegada pertencem à coordenada do destinatário. As duas últimas precisam satisfazer o cutoff de evidência. Um pacote recebido cedo, mas ainda indisponível para uso, não passa; um pacote que já existia, mas só chegou depois, também não passa.

Uma estimativa preserva emissão, alvo, cutoff, evidências exatas, referência e versão, modelo e versão, contexto de ação e possibilidades. A classificação temporal é calculada:

| Relação na coordenada local | Classe registrada |
|---|---|
| Alvo posterior à emissão | `forecast` |
| Alvo igual à emissão | `nowcast` |
| Alvo anterior à emissão | `retrodiction/smoothing` |

Essa classificação indica a relação temporal; não prova que um algoritmo estatístico particular de smoothing foi aplicado. O modelo declarado permanece separado. Probabilidades são opcionais. Um conjunto de possibilidades sem distribuição não recebe probabilidades uniformes nem frequências históricas automaticamente.

## Épocas diferentes

`TimePoint` contém `clock`, `epoch` e um inteiro `tick`. Não há época universal, conversão tácita para UTC ou pressuposto de que um tick seja um segundo. Dois observadores podem registrar seus próprios relógios e origens no mesmo journal. A demonstração faz isso.

A ordenação entre instantes de relógios/épocas diferentes é rejeitada. Uma tradução entre coordenadas precisaria ser introduzida explicitamente em uma camada externa, com sua própria procedência e incerteza. Esta rodada não inventa tal tradução. Uma observação pode conservar um tempo de evento estrangeiro enquanto registra sua chegada no relógio do destinatário; isso não converte automaticamente o evento para a época dele.

## Revisões e resultados

Os registros aceitos são congelados, usam estruturas imutáveis e são expostos por uma tupla. IDs não podem ser reutilizados. Uma revisão de estimativa ganha ID novo, aponta `revision_of`, mantém alvo/referência/emissor e exige emissão posterior. A previsão original continua disponível exatamente como foi registrada.

Um outcome aponta uma observação e tem versão explícita. A comparação guarda a estimativa exata, o outcome exato, sua versão, o alvo, a referência, o modelo e a hora da comparação. Um resultado que só chega depois pode avaliar uma previsão emitida antes; ele não pode ser acrescentado retrospectivamente à evidência dessa previsão. Sua incorporação posterior exige outro registro, que será retrodicção se o alvo já estiver no passado.

Quando o resultado está fora do conjunto de possibilidades, a comparação registra `outcome_outside_declared_domain` e deixa a probabilidade como `null`. Isso evita converter ausência de estado no domínio em uma atribuição silenciosa de probabilidade zero. Não há escore agregado nesta rodada.

## Demonstração preservada

`JOURNAL_DEMO.jsonl` contém todos os 14 registros sintéticos, sem omitir os tempos ou as referências. A previsão original, emitida no tick 110 para o tick 120, atribui 0,3 a `on`. O primeiro outcome é `on`, e a comparação preserva esse 0,3. Uma revisão emitida no tick 124 incorpora o resultado e recebe a classificação de retrodicção. Mais tarde, uma versão corrigida do outcome informa `off`; a nova comparação recupera os 0,7 que a previsão original já atribuía a esse estado. A comparação anterior permanece ligada à versão anterior do resultado.

A demonstração também inclui um nowcast sem probabilidades, um segundo observador com época própria, um evento estrangeiro e uma política qualificada com `authorizes_action=false`. Todos os valores são inventados para exercício do contrato. Nenhum instrumento físico foi usado.

## Ensaios do produtor

Os testes dirigidos verificam classificações, épocas, destinatários, chegada e disponibilidade tardias, cutoff/modelo posteriores, revisão imutável, comparação versionada, tipos estritos, NaN/Inf, domínio e soma probabilística. Incluem números inteiros extremos para que a rejeição não se transforme em overflow incidental. Também verificam que estimativas não entram pela API de observação e que comparações fabricadas não entram diretamente pelo append.

Os resultados completos ficam em `TESTES_PRODUTOR.json` e `TESTES_PRODUTOR.txt`. Esses resultados são do produtor. A revisão independente pertence a outro agente e deve permanecer separada.

Reprodução local:

```sh
python run_checks.py
python demo.py
```

## Alcance da garantia

O append-only é lógico dentro da API do processo. Não é armazenamento resistente à adulteração; alguém com acesso à memória interna ou aos arquivos pode modificá-los fora da API. A fonte física é declarada pelo produtor da observação; este protótipo não autentica instrumentos, identidades, relógios, disponibilidade declarada nem o treinamento do modelo. As barreiras temporais verificam as dependências explicitamente registradas, não conhecimento escondido ou dados omitidos pelo chamador.

O domínio observado é categórico e pequeno. Conversão de grandezas contínuas, alinhamento entre épocas, incerteza de sincronização, tradução entre referências e metrologia física permanecem fora deste núcleo. Essas delimitações são parte do contrato e não devem desaparecer quando o protótipo for usado como referência para outros estudos.
