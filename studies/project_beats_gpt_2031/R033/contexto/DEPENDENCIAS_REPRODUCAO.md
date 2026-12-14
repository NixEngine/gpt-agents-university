# Dependências exatas para reprodução pública R033

## Três entradas necessárias

O adaptador necessita dos três CSVs completos abaixo, resultados próprios da reprodução instrumentada R031. Foram conferidos tamanhos e SHA-256 dos arquivos locais, sua igualdade com a cópia de publicação e com os membros do ZIP R031. Nenhum arquivo foi copiado, movido ou alterado nesta conferência; nenhum modelo foi executado.

| Arquivo | Bytes descomprimidos | SHA-256 | Bytes comprimidos já observados no ZIP R031 |
|---|---:|---|---:|
| `case_32_steps.csv` | 8.797.281 | `456c648f776d9fef8f4dddbb7a37a36683a125ed3d9df4b6ecbda045a027dae1` | 1.335.250 |
| `case_1560_steps.csv` | 10.139.414 | `48f1a3a0eba74e0e12d91b67bf52b698254459768b91faf8835e6fed1026e1f1` | 955.576 |
| `case_1749_steps.csv` | 9.900.578 | `4c503afb8b59caf24e1d2b2dc9f3d2573059a38cda5c21cd71579cf5c59f8ab7` | 1.710.180 |

**Total descomprimido: 28,837,273 bytes (28.837 MB; 27.501 MiB).** A soma dos três conteúdos comprimidos no ZIP existente é **4,001,006 bytes (4.001 MB)**, antes dos cabeçalhos do contêiner. Isso fornece estimativa concreta de **aproximadamente 4 MB adicionais** para incluir as entradas no ZIP R033 sob compressão comparável. O tamanho final da publicação depende dos demais códigos, registros e resultados R033; não foi estimado como se já houvesse ZIP final.

Caminhos locais existentes:

- `/workspace/scratch/55d54173ee99/gpt2031/R031/drenagem/resultados/passos/case_32_steps.csv`
- `/workspace/scratch/55d54173ee99/gpt2031/R031/drenagem/resultados/passos/case_1560_steps.csv`
- `/workspace/scratch/55d54173ee99/gpt2031/R031/drenagem/resultados/passos/case_1749_steps.csv`

## O que a publicação R031 expõe

A verificação local de publicação registra commit **`441b23660bbbb21ea1f55bff341aa6c0416c286c`**, 58 correspondências de 58 arquivos e `all_match=true`. Nessa relação de arquivos publicados não há nenhum dos três CSVs individualmente: a lista de coincidências é `[]`. O documento `PUBLICACAO_GAU_R031.md` também declara os CSVs volumosos dentro do ZIP. Esta é uma conclusão sobre a publicação verificada, sem nova consulta ao estado atual de HEAD.

O arquivo publicado é `studies/project_beats_gpt_2031/R031/DADOS_NUMERICOS_COMPLETOS.zip`, com 4,191,500 bytes, SHA-256 **`a0684ac0947c131c5b00d583a03cd5753379f9a5a8e4a7044305af222541838f`**. A verificação de publicação conserva para ele o blob Git **`e80ff84e9bb3d9bfd4b339a856744c98b7815d39`**, com correspondência local/remota. O metadata de preparação ainda contém flags `prepared_only=true` e `uploaded=false`; essas flags descrevem a preparação e não anulam o recibo posterior de publicação verificada.

Os nomes internos efetivamente encontrados são `R031/drenagem/resultados/passos/case_32_steps.csv`, `R031/drenagem/resultados/passos/case_1560_steps.csv` e `R031/drenagem/resultados/passos/case_1749_steps.csv`. **O prefixo `R031/` já existe dentro do ZIP.** Para obter o layout esperado, extrair na raiz que conterá `R031`, evitando criar `R031/R031`. As três identidades de bytes conferem tanto com o ZIP quanto com a cópia de publicação.

## Topologia proposta para o ZIP R033

Usar uma raiz comum do pacote, com estes caminhos internos:

| Caminho interno | Conteúdo |
|---|---|
| `R033/README.md` e `R033/MANIFEST_PUBLIC.json` | Instruções finais e inventário de todos os arquivos incluídos. |
| `R033/adaptador/` | Adaptador, suas dependências próprias preservadas e registros da execução R033. |
| `R033/revisao/` | Critérios e resultados da revisão R033. |
| `R033/relogios/` | Ponte sintética R027, módulo preservado e resultados completos. |
| `R033/contexto/DEPENDENCIAS_REPRODUCAO.md` | Este mapa de dependências. |
| `R031/drenagem/resultados/passos/case_32_steps.csv` | CSV íntegro, hash acima. |
| `R031/drenagem/resultados/passos/case_1560_steps.csv` | CSV íntegro, hash acima. |
| `R031/drenagem/resultados/passos/case_1749_steps.csv` | CSV íntegro, hash acima. |

A montagem deve incluir somente esses três resultados próprios como dependências R031, sem a pasta de originais recebidos de Gemini/Cedro, sem ZIP recebido de terceiros e sem fonte Tesla. Acrescentar no manifesto público a origem R031, os tamanhos e hashes acima. Incluir uma segunda cópia do ZIP R031 inteiro seria desnecessário para esta dependência específica.

## Resolução de caminhos proposta ao produtor

O significado sugerido de `--source-root` é **a raiz que contém a pasta `R031`**. A resolução concreta fica `source_root / "R031/drenagem/resultados/passos" / nome_csv`. No workspace atual, essa raiz é `/workspace/scratch/55d54173ee99/gpt2031`; no pacote extraído, será a raiz comum com `R031/` e `R033/` irmãos. Para um runner localizado em `R033/adaptador/`, um padrão relativo pode ser obtido com `Path(__file__).resolve().parents[2]`, sem depender do diretório de trabalho.

Esse é um contrato de caminho proposto e comunicado ao produtor; esta nota não afirma que a CLI já implemente o argumento. A instrução final de reprodução deve usar o nome efetivo do runner e os argumentos efetivamente entregues. Registrar caminhos relativos, conferir os três hashes antes da leitura e manter o identificador de origem R031 permite reproduzir o transporte de dados preservados sem reexecutar a simulação física.

## Fontes locais da conferência

- `publicacao_031/VERIFICACAO_PUBLICACAO_GAU_R031.json` — SHA-256 `98ef224377f2467507f91b63433fb602d6f8c7e97251cfcb44ba4e8265d832a4`.
- `publicacao_031/DADOS_NUMERICOS_COMPLETOS_METADATA.json` — SHA-256 `44638e89ec6bd89a2a03c67d151f1ec410f1ab2d70e3809275db0abb7cc24d92`.
- `publicacao_031/PUBLICACAO_GAU_R031.md` — SHA-256 `06fe6f9f120a2fda1300430c081a195d561235ea2faac91a63404df06943127a`.
- `publicacao_031/R031/MANIFEST_PUBLIC.json` — SHA-256 `9aedb694486edfb71eefc367740b1735e7096c30e9bdb400f1d4c187cee67332`.

As comparações realizadas foram de presença, tamanho e integridade de arquivos. Não houve novo ensaio de relógio, reconstrução de trajetórias ou execução de modelo.
