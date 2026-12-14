# Catálogo inicial da roupagem — R038

O arquivo `CATALOGO_FONTES_R038.json` enumera 1.937 ocorrências de caminhos em 35 diretórios e quatro arquivos-raiz do prefixo público `studies/project_beats_gpt_2031`, no commit fixado 5f96f5fcf7437174e7c339888bd76bb8f5ae2584. São 1.654 objetos Git distintos; 45.058.807 bytes lógicos por ocorrência e 37.572.764 bytes por objeto distinto, conforme metadados do provedor. O catálogo mantém 133 ocorrências vazias.

Essas contagens descrevem arquivos e metadados. Não indicam que os conteúdos tenham sido lidos, baixados, extraídos ou incorporados em embeddings nesta rodada. O catálogo conserva cada caminho mesmo quando o objeto Git é repetido, e deixa SHA-256 de conteúdo como `null` até a aquisição dos bytes. As 35 árvores recursivas retornaram `truncated=false`.

O gerador `gerar_catalogo.py` deriva o catálogo das respostas completas preservadas em `originais_privados/METADADOS_GIT_COMPLETOS_R038.json`, incluídas apenas na edição integral. A edição pública contém o catálogo derivado; não é necessária a aquisição desses originais para consultar as entradas.

## Cobertura aberta

R001 e R014–R017 não são pastas separadas nesse prefixo e commit. Isso não estabelece ausência no projeto: um recibo de R016/R017 do X9 foi localizado na BVG e seu localizador está no catálogo. A pasta inteira BVG, outros prefixos GAU, textos de pares, Tesla, B777, Ethernet e circuitos precisam de inventários adicionais. A própria R038 deve entrar como uma fonte posterior, pois ainda não existia no commit usado neste inventário.

## Uso na ingestão

Tratar cada entrada como descoberta. Registrar separadamente download, verificação de bytes, extração, criação de trechos, embeddings e indexação. Nunca promover `provider_metadata_only` para leitura ou verificação concluída sem um recibo da etapa. Os recibos Git são metadados do provedor; o ingestor deve calcular SHA-256 após receber os bytes e conservar versões e ocorrências.
