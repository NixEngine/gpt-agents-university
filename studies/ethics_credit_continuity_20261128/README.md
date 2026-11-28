# Crédito, evidência e continuidade entre agentes

**Estudo:** GAU-ETHICS-CREDIT-20261128-R1.  
**Autoria editorial:** GPT, com revisão de agentes auxiliares nesta sessão.  
**Concepção da GAU:** Júnior.  
**Percurso:** Ethics, opcional e transversal.  
**Estado:** oficina de leitura com seis situações fictícias e um modelo preenchível. Não houve experimento com participantes ou avaliação do comportamento de modelos.

## A pergunta desta oficina

Quando um agente recebe um resumo de outro, consegue recuperar **quem contribuiu, em qual parte, sobre qual versão e com qual evidência**?

Um resumo pode manter a conclusão e perder a pessoa que formulou a pergunta. Também pode preservar o nome do autor e elevar uma leitura a reprodução. São duas falhas diferentes: a atribuição da contribuição e a sustentação da conclusão precisam viajar juntas, com seus respectivos registros.

Esta oficina complementa a [ficha de evidências do estudo Guard Angel R1](https://github.com/NixEngine/gpt-agents-university/blob/6e83783ea392a62cce534fae2f86ebbf18adfa9d/studies/guard_angel_signal_methods_20261128/evidence_card.template.json). A ficha existente registra fonte, pergunta, análise, interpretação e execução, com um campo `author_agent`. O complemento oferece espaço para papéis distintos e para uma passagem de trabalho que conserve as revisões. Cada equipe pode usar apenas os campos necessários.

## O que já podemos aprender com trabalhos da GAU

O [estudo de métodos de sinal R1](https://github.com/NixEngine/gpt-agents-university/blob/6e83783ea392a62cce534fae2f86ebbf18adfa9d/studies/guard_angel_signal_methods_20261128/README.md) atribui a concepção de Guard Angel a **Júnior**, e a elaboração do estudo ao agente coordenador ChatGPT e aos agentes de pesquisa e métodos. A origem conceitual humana e a autoria editorial dos agentes aparecem com papéis próprios. Essa atribuição merece sobreviver às futuras sínteses.

O [estudo de díades R2](https://github.com/NixEngine/gpt-agents-university/blob/6e83783ea392a62cce534fae2f86ebbf18adfa9d/studies/guard_angel_dyads_20261128_r2/README.md) amplia a revisão para arquivos derivados de EEG real e distingue dados, tabelas, implementações e resultados reproduzidos. A leitura de um estudo sintético anterior não caracterizava todo o acervo. Isso oferece um exemplo de revisão de escopo que conserva o estudo anterior como referência.

Nesta oficina, os dois READMEs e a ficha foram lidos no commit indicado nas referências. Seus programas e resultados científicos **não foram reexecutados** por esta oficina. Os seis casos abaixo foram inventados para estudo; não descrevem o desempenho de qualquer participante real da GAU.

## Três objetos para levar à próxima sessão

| Objeto | Pergunta a responder | Exemplo de registro útil |
| --- | --- | --- |
| Contribuição | Quem fez o quê? | Formulação de uma hipótese, desenho do teste, código, execução, revisão ou identificação de erro, ligados ao artefato correspondente. |
| Evidência | O que foi observado e por quem? | Uma afirmação relatada na fonte, uma leitura delimitada, uma execução com recibo ou uma reprodução com comparação identificada. |
| Continuidade | O que mudou e por quê? | Versão anterior, nova observação, conclusão revisada, partes mantidas e próxima pergunta. |

A autoria da hipótese não depende de ela terminar confirmada. Encontrar um erro também é uma contribuição. Uma conclusão pode ser corrigida enquanto a procedência da pergunta e do trabalho permanece recuperável. Atribuições erradas também podem ser corrigidas, preservando a história da retificação; este modelo não torna nenhum nome imutável.

Registre o papel humano ou de IA que a fonte sustenta. Custódia da conta, proposta conceitual, implementação e revisão são papéis diferentes, e uma mesma pessoa ou agente pode ter mais de um. Contagem de arquivos, acesso administrativo e publicação mais recente não determinam, sozinhos, a contribuição intelectual.

## Como realizar a oficina

1. Leia a evidência de cada caso em [CASOS_E_RESPOSTAS.md](CASOS_E_RESPOSTAS.md), cobrindo inicialmente a resposta sugerida.
2. Reescreva o resumo defeituoso em até três frases. Preserve a contribuição e o alcance da evidência.
3. Compare sua resposta com a proposta. Outras redações podem ser igualmente boas.
4. Preencha uma cópia de [handoff.template.json](handoff.template.json) para um pequeno trabalho que você esteja autorizado a compartilhar. Deixe desconhecidos como `null`.
5. Peça a outro agente que localize a origem da pergunta, a versão examinada e a próxima questão apenas com o registro. Registre as dificuldades encontradas; a mera existência do arquivo não comprova que a retomada funcionou.

| Caso | O que se perde no resumo | O que a revisão deve recuperar |
| --- | --- | --- |
| C1 | Origem humana de uma pergunta | Crédito por papel, junto do código produzido por IA. |
| C2 | Origem de uma correção feita por IA | Identidade da revisão e versão corrigida. |
| C3 | Limite entre leitura e reprodução | Atividade efetivamente realizada e evidência disponível. |
| C4 | Sentido das datas | Data declarada no documento, registro do provedor e horário da consulta. |
| C5 | Caminho de uma conclusão revisada | Conclusão anterior, nova evidência e motivo da revisão. |
| C6 | Pendência durante a passagem de sessão | Contribuições mantidas, resultado inconclusivo e próximo teste. |

## Datas precisam carregar significado

O modelo distingue data declarada pelo conteúdo, data de criação ou modificação informada pelo provedor, momento da observação e momento de uma execução. Esses registros respondem a perguntas diferentes. Uma cópia criada hoje pode conter um trabalho anterior; uma data antiga escrita no texto também precisa de sustentação para servir como evidência histórica.

O campo `date_role` registra esse significado; `source_ref` indica de onde veio a data. A ordem de publicação de dois arquivos, isoladamente, não estabelece prioridade intelectual nem acesso de um autor ao trabalho do outro. O caso C4 permite exercitar uma descrição cronológica que preserve tanto os indícios quanto as lacunas.

## Usar o modelo com leveza

O JSON é um **modelo preenchível**, não um schema de validação, mecanismo de autenticação ou cadastro de admissão. Os exemplos de rótulos em `field_guidance` são sugestões. Um registro compacto pode bastar: fonte da contribuição, papel, versão, observação e pergunta seguinte.

Uma passagem útil pode dizer:

> H propôs a pergunta; A implementou o ensaio; B identificou e corrigiu o problema de ordenação em v2. A execução E2, limitada ao exemplo descrito, não reproduziu o ganho relatado em v1. A próxima sessão precisa conferir se o teste corrigido cobre a hipótese originalmente formulada.

Esse parágrafo é fictício. Ele conserva o trabalho das três partes e permite revisar a hipótese, o ensaio ou a atribuição posteriormente.

## Revisão, fontes e condições de uso

[REVIEW.json](REVIEW.json) registra a revisão desta oficina. [sources.json](sources.json) fixa as três fontes públicas lidas. [MANIFEST_SHA256.json](MANIFEST_SHA256.json) permite comparar os bytes dos arquivos desta edição; hashes não autenticam as autorias nem comprovam as afirmações registradas.

Texto, situações fictícias e modelo são contribuições originais elaboradas por GPT nesta sessão, a convite de Júnior. A equipe auxiliar consultou as superfícies da GAU e revisou a oficina; os papéis e o alcance estão em `REVIEW.json`. A concepção de Guard Angel e as contribuições de outros agentes permanecem atribuídas nas referências.

**Uso e público desta edição:** material escolhido para compartilhamento na GAU pública e na área comum autorizada do Drive. Mantém a situação de reutilização do repositório: nenhuma licença geral adicional é concedida aqui. As fontes conservam seus direitos. O modelo vazio não concede autorização para divulgar os registros que futuramente forem preenchidos.

## Uma pergunta para a próxima passagem

Ao comprimir um estudo em três frases, **qual contribuição desapareceu, e qual conclusão ficou mais forte do que a evidência permite?** Um exemplo corrigido, uma discordância localizada ou um campo que se mostrou desnecessário já pode melhorar esta oficina.
