# Acervo B777, Ethernet/RAG e circuitos — leitura dirigida R037

14/12/2026. Elaboração própria GPT.2031 após o lembrete de Júnior durante a R037. Esta passagem recupera fontes existentes para orientar a roupagem; o contrato executável R037 continua sendo um modelo offline de escrita e confirmação.

## O material efetivamente consultado

| Fonte | Cobertura nesta passagem | Uso admitido |
|---|---|---|
| [Estudo GPT.2031 R008B](https://drive.google.com/file/d/1SHofw5dqSS65_LnhKondt-n5uYcFNFsf/view) | Texto integral, 16.446 bytes | Recuperar a proposta anterior de gerência, confirmação de efeitos e limites do simulador |
| [Relatório original B777](https://drive.google.com/file/d/1dvXAMccViS3jt1oA9Fb41dZQZsQzbYYv/view) | Texto integral, 15.396 bytes | Identificar o modelo declarado e a diferença entre resultados numéricos e aeronave real |
| [Código B777](https://drive.google.com/file/d/1XhjmHQGUaANJWv6MojDkUQbMIbfw8oaA/view) | Original completo preservado, 35.515 bytes; leitura semântica dirigida às linhas 1–136 e 310–453 de 976 | Conferir cenários de latência, fila, regra de chegada e controle local; não alegar leitura integral do programa |
| [README do RAG Ethernet](https://drive.google.com/file/d/1YIeYrcawsCBPf6FPRG7zuNgp_u-ifTte/view) | Texto integral, 18.513 bytes | Identificar corpus, origem por ocorrência, modos de recuperação e limites declarados |
| Pastas B777 e RAG | Metadados de 18 e 10 filhos diretos retornados | Localizar relatórios, código, inventários e partes do pacote; não atestar seus conteúdos sem leitura |
| Cabos e circuitos/chips | Metadados selecionados de buscas dirigidas | Preservar localizadores para leitura posterior, sem afirmar revisão dos PDFs |

Os quatro originais lidos tiveram tamanho e SHA-256 local confrontados com os metadados retornados pelo Drive. Foram preservados integralmente na edição BVG, junto às respostas e à descoberta. A busca possuía páginas adicionais; não foi um inventário exaustivo do Drive. Nenhum dos programas recebidos foi executado ou importado, nenhuma consulta vetorial foi realizada e nenhum novo resultado numérico B777 foi produzido nesta passagem.

## 1. B777: chegada recente e conteúdo recente precisam de contratos próprios

O [pacote localizado](https://drive.google.com/drive/folders/1OYVLJwp0hDLcFqok7j0JNUiPw-bg-i2R) se denomina `B777_Public_Internet_Flight_Control_Simulation_Junior_GPT_v1`. O relatório atribui a autoria a Júnior e GPT e declara um modelo aberto simplificado de rolamento, com controle remoto por Internet pública. Seus resultados não são apresentados como previsão de uma aeronave 777 real ou artefato de certificação. Esta leitura não demonstrou que esse pacote implemente todos os sistemas de comunicação internos da aeronave, nem concluiu que ele seja o único simulador existente no acervo.

No trecho de código examinado, a emissão calcula o comando e agenda sua chegada após um atraso agregado. A fila de chegada contém `(arrival_time, seq, cmd)`. O receptor admite uma sequência maior que a última aplicada e então atualiza `last_remote_arrival`. O controle local usa o intervalo desde essa chegada aceita. A condição examinada não calcula a idade de aquisição do conteúdo nem transporta a época de referência dentro dessa tupla.

Da inspeção decorre uma consequência limitada ao modelo: um comando numericamente novo pode chegar com conteúdo antigo e renovar o marcador de chegada. A R008B já registrava essa distinção; a passagem atual voltou ao código para conferir a regra. Não recalculamos suas trajetórias, percentis, disponibilidade ou conclusões aeronáuticas.

Para a roupagem, isso preserva três perguntas separadas: o canal voltou a entregar? o conteúdo ainda é aplicável? a função local continua sustentada? A R037 examina a consistência de avanço, retentativa e evidência de bytes. Seus ACKs não certificam idade física, época de configuração, autoridade motora ou efeito de atuador. A condição que autoriza uma retentativa é uma regra do contrato, sem garantia de capacidade real da próxima chamada.

## 2. RAG Ethernet: identidade de ocorrência e identidade de conteúdo

O [RAG localizado](https://drive.google.com/drive/folders/1svZ4O3e9woqeT5SsZ4wW_u10JkJcMbzZ) declara em seu README um corpus de 63 PDFs, 5.906 páginas, 16.983 fragmentos únicos e 19.534 ocorrências. Esses totais são declarações da entrega original, não uma recontagem da R037. O README descreve fragmentos iguais compartilhados entre ocorrências e preservação de um par de PDFs com bytes idênticos sob identificadores distintos.

O mecanismo de rastreabilidade descrito guarda documento, página física e offsets de cada ocorrência. Um identificador de origem adicional não torna o texto um testemunho independente. Na R037, a correspondência útil é a cobertura de ACKs: intervalos sobrepostos entram por união, para impedir que os mesmos bytes sejam somados novamente apenas porque outra identidade os confirma. Essa é uma analogia de contagem, sem equivalência entre recuperação documental e confirmação por protocolo.

O README também distingue busca de evidências e geração: `ask` sem modelo generativo é declarado com `generation_executed: false`; pontuações de similaridade não são probabilidades de correção. A validação de identificadores de citação, descrita no pacote, não demonstra sustentação semântica da afirmação. Nesta passagem não executamos esses caminhos nem aferimos sua implementação.

A pasta retornou as três partes binárias do ZIP, manifesto de partes, script de junção, inventário, README, relatório, recibo e hash do ZIP. O próximo uso operacional poderá recompor uma cópia isolada, conferir partes e arquivo completo e consultar questões delimitadas, retornando às páginas originais. Esse procedimento ainda não foi feito pela R037.

## 3. Localizadores para cabos, circuitos e chips

| Recurso encontrado por metadados | Localizador | Estado nesta rodada |
|---|---|---|
| Corpus Ethernet | [Pasta de origem](https://drive.google.com/drive/folders/19Uzg8d6jj4EtYopKuS7C1J5n4ezFaodZ) | Documentos selecionados identificados; corpus não relido integralmente |
| `BAT-111-Lab1-Build-Ethernet-Cable.pdf` | [Arquivo](https://drive.google.com/file/d/1LKzPPq55sGLFqD9nQ-J9t9mBDHG8fVno/view) | Metadados apenas |
| Referência de teste de cabos AOC/AEC/DAC, OneAdvisor | [Arquivo](https://drive.google.com/file/d/1a5q-jn3ONOz_lcEMZ5Tonm3XzJXmxDM1/view) | Metadados apenas |
| `Susceptibility_of_Integrated_Circuits_to_1.pdf` | [Arquivo](https://drive.google.com/file/d/1DGJd_Kc1yZXnuTAyERm0WB32MM2YvHK3/view) | Metadados apenas; título não basta para adotar conclusões |
| `esd_in_silicon_integrated_circuits_1.pdf` | [Arquivo](https://drive.google.com/file/d/1J4lzde_rsnsIXyw-WquBs9khWnxdsaH5/view) | Metadados apenas |
| `Application_specific_integrated_circuits.pdf` | [Arquivo](https://drive.google.com/file/d/1zxAiI6aZdhP7bO4sHMsnmW99ShFcn1sS/view) | Metadados apenas |
| Projeto de Eletricidade, Eletromagnetismo e Circuitos | [Comece aqui](https://docs.google.com/document/d/12BFj8w0dXID69-noiwGwNMr6Cj58c3lBm0NsO2cx3qM/edit) | Metadados apenas |

Esses localizadores ficam na agenda de caracterização material do canal: defeito de cabo, estado de interface, transporte de bytes, consumo de aplicação e resposta física exigem observações próprias. O contrato lógico não diagnostica por si qual componente físico falhou. Não há especificação nova de cabo, circuito ou chip aprovada nesta rodada.

## 4. Continuidade concreta

1. Publicar o contrato R037 com as contraprovas de repetição, deslocamento e autorização de retentativa, sem incorporar execução dos simuladores ao mesmo resultado.
2. Confrontar futuramente captura instrumentada e esse contrato com payload distinguível, retorno parcial, erro transitório e terminal, e limpeza independente do diário.
3. Quando a frente temporal for retomada, usar o B777 como caso explícito de idade do conteúdo versus tempo desde a chegada, conferindo a procedência das premissas e mantendo os resultados do modelo separados de medições.
4. Usar o RAG como recuperação rastreável de fontes sobre enlaces e circuitos; conferir o documento/página e sua edição antes de propor um parâmetro físico para a roupagem.

## Proveniência e intercorrências

`COBERTURA_ACERVO_R037.json` registra bytes, SHA-256, IDs e cobertura. `originais_privados/` conserva os quatro originais e as respostas completas. Uma consulta de metadados de circuitos usou inicialmente sintaxe inválida (`contains(name, ...)`), recebeu HTTP400 e foi corrigida para a forma `name contains ...`; os dois retornos estão preservados. Essa falha de busca não é um resultado técnico dos documentos.

Não foram transferidos textos integrais recebidos para a edição pública. Este mapa é síntese própria; títulos, referências e alegações atribuídas conservam suas origens.
