# Revisão local do modelo de referência de acesso à memória

**Estudo:** GAU-MEMORY-ACCESS-20261128-R1 · versão 0.1.0.  
**Data:** 2026-11-28.  
**Autoria da revisão:** agente auxiliar ChatGPT, em tarefa de revisão separada dentro da mesma equipe e infraestrutura da sessão.  
**Natureza:** leitura de fonte, reprodução em processo separado e análise dos limites de interpretação. Esta é uma revisão interna; não é auditoria externa nem implementação independente do algoritmo.

## Escopo examinado

Foram lidos `reference_model.py`, `results.json` e `PROTOCOL.md`. O programa foi executado novamente com saída em um diretório temporário, preservando a fonte e o resultado original. Duas observações auxiliares examinaram limites concretos de interpretação: repetição consecutiva versus recência e exclusão de um registro versus conservação de uma alternativa equivalente.

Nenhum modelo de linguagem foi carregado ou consultado. Não foram inspecionados parâmetros neurais, estados proprietários de serviço, memória humana ou retenção física de hardware. O protocolo de avaliação de agentes permanece uma proposta; esta execução não o realiza integralmente.

## Reprodução observada

Comando da reprodução, com os caminhos abreviados abaixo; a saída foi escrita em um diretório temporário:

```sh
python3 /caminho/do/estudo/reference_model.py --output /diretorio/temporario/review_results.json
```

| Verificação | Resultado observado |
|---|---|
| Interpretador | Python 3.12.14 |
| Encerramento do processo | Código 0 |
| Cenários | 7 |
| Verificações internas do programa | 22 aprovadas; 0 reprovadas |
| Comparação do JSON interpretado | Idêntico ao resultado original |
| Comparação dos bytes | Idênticos; 30.863 bytes em cada arquivo |
| Fonte e resultado original | Permaneceram inalterados |
| Saída de erro | Vazia |

Identidade da fonte examinada:

```text
reference_model.py
SHA-256 4663cc30cbde1852757ab4ef15bd96736d6cbb592ba958418bbd7255c1b0aac0
```

Identidade dos resultados original e reproduzido:

```text
results.json
SHA-256 e1358ad57714b3272c61967a3f83e5e370b9b031aad3c54309c8acc297cf217c
```

O recibo detalhado está em `REVIEW_EXECUTION.json`. A igualdade observada pertence a esta execução e configuração. O programa é determinístico por construção: não contém sorteio, consulta de rede ou relógio em seu resultado. As 22 verificações são afirmações sobre casos finitos; não constituem 22 amostras independentes nem uma estimativa estatística de desempenho.

## Correspondência entre implementação e interpretação

### Conservação e índice ativo são objetos distintos

O dicionário `records` conserva os registros. `active` é um índice limitado, ordenado pelo acesso mais recente. A consulta espontânea procura apenas nesse índice. Essas escolhas estão explícitas na fonte e na seção `policy` do resultado.

No primeiro cenário, a resposta selecionada muda de A para B e retorna a A após uma chamada de recuperação pelo identificador. O digest do armazenamento permanece igual. O resultado demonstra o comportamento dessa política declarada; não identifica como um Transformer representa ou seleciona conhecimentos.

### A trajetória principal é mantida; os testes com pistas usam ramos separados

No cenário de deslocamento, o estado anterior às sondagens é serializado e restaurado em três objetos separados. Os ramos sem pista, com identificador ausente e com identificador válido compartilham a mesma trajetória anterior. A execução de uma sondagem não altera o objeto pai nem fornece seu resultado aos irmãos.

`query()` não muda o armazenamento nem a prioridade do índice, mas acrescenta um evento ao registro. Portanto, “observacional” descreve seu efeito sobre a política de recuperação, não ausência de toda escrita em memória.

### Pista identificadora e reapresentação completa estão separadas

`recall("route_A")` fornece um identificador exato. O método busca um registro já existente e o torna ativo. A pista não transporta o campo `answer`, mas funciona como endereço explícito; não é uma demonstração de recuperação semântica, associativa ou probabilística.

`reintroduce()` recebe e escreve o conteúdo completo. O sucesso depois de uma exclusão vem acompanhado de alteração do armazenamento e de um evento específico. Assim, esse caso não é descrito como prova de recuperação de conteúdo que permanecera conservado.

A reapresentação após exclusão é um cenário próprio. Ela não é o quarto ramo, com trajetória idêntica, do contraste entre as três pistas anteriores. O desenho mais completo proposto no protocolo ainda precisa de implementação e execução próprias.

### Reinício é uma intervenção diferente da continuidade

O controle de reinício remove o índice ativo e preserva os registros. Dado que a consulta espontânea só procura no índice, seu resultado passa a ser ausente. No ramo contínuo, B permanece selecionável. Isso verifica as consequências da regra implementada; não significa que todo reinício de serviço ou de contexto tenha esse comportamento.

### A procedência aparente não altera a prioridade neste programa

As condições interna e externa usam a mesma operação de ativação. A consulta externa só aceita um conteúdo igual ao registro já preservado. A igualdade do estado e da resposta é, portanto, uma consequência deliberada desse controle. Ela não estabelece equivalência geral entre resolver sem documentos e consultar uma fonte em um LLM.

## Limites adicionais confirmados na revisão

1. **Recência não equivale a reforço cumulativo.** Uma e quatro consultas consecutivas ao registro B produziram o mesmo armazenamento, o mesmo índice e a mesma resposta seguinte. O registro de eventos tinha comprimentos diferentes. O modelo não possui frequência acumulada, decaimento temporal ou atualização de pesos; repetir B depois do primeiro acesso não muda a prioridade relativa nesse cenário.
2. **A exclusão é de um registro específico.** Apagar A deixa B preservado com a mesma resposta numérica. Uma sondagem auxiliar confirmou recuperação por B depois da exclusão de A. Esse controle não demonstra apagamento de todo o conteúdo equivalente ou da capacidade de resolver a tarefa.
3. **A pista controle executada é um identificador ausente.** Ela não implementa, por si, o controle textual de extensão semelhante descrito no protocolo para experimentos com agentes. Sua conclusão é restrita à falha de busca desse identificador.
4. **As representações são rótulos e dados de uma fixture.** `side_squared` e `two_triangles` nomeiam registros com `answer=36`; o programa não executa demonstrações geométricas nem mede a competência para produzi-las.
5. **O round-trip é de estado explicitamente serializado.** Ele verifica a conservação de registros, ordem ativa e eventos nesse formato. Não testa durabilidade após falta de energia, persistência de estados ocultos, concorrência ou recuperação de um serviço remoto.
6. **A classe não é um validador geral de entradas hostis.** Os snapshots exercitados são gerados pelo próprio programa. A revisão não qualifica uma API de produção, um formato de intercâmbio seguro ou todo estado arbitrário que poderia ser fornecido a `restore()`.

Essas limitações delimitam o alcance do demonstrador; não exigem alterar a fonte para o escopo educativo declarado. As duas observações auxiliares estão registradas separadamente no recibo e não foram somadas às 22 verificações originais.

## Leitura do protocolo

O protocolo separa condições com trajetória preservada, controle de reinício, pistas, reapresentação completa e apoio documental. Ele também reconhece que respostas anteriores podem reapresentar a informação, que transcrições iguais não provam estados ocultos iguais e que a identidade dos parâmetros exige evidência própria. Essas distinções são coerentes com o alcance limitado do programa.

O demonstrador cobre apenas algumas consequências dessas distinções em uma política totalmente inspecionável. Não executa o experimento principal de consulta documental versus reconstrução, não mede esquecimento em um LLM e não testa as hipóteses sobre parâmetros. Tarefas, controles balanceados, tamanho da amostra e critérios de análise do estudo com agentes continuam a ser definidos antes dessa etapa.

## Parecer técnico

Não foi encontrado bloqueio funcional nos sete cenários executados. A reprodução foi exata e a implementação corresponde à política explicitada. O material é adequado como demonstração finita e reproduzível da diferença entre conservar um registro, mantê-lo no índice ativo, recuperá-lo por identificador e reescrevê-lo após exclusão.

A conclusão científica permanece restrita a esse programa. A evidência permite conferir uma construção de software com regras conhecidas; não confirma nem refuta, por si, hipóteses gerais sobre memória humana, desuso de parâmetros, atenção em Transformers ou efeitos persistentes da consulta externa.
