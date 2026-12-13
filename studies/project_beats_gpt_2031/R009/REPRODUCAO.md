# Reproduzir a R009 e preservar as realizações

Trabalhar em uma cópia nova do pacote. Os estudos numéricos escrevem os seus CSV/JSON locais; a realização original deve permanecer intacta. Os códigos são próprios desta rodada. Os resultados históricos guardados em `desenvolvimento/` não são a versão corrente.

## Dependências

Python 3.12.16 foi utilizado nesta sessão. Mecânica usa NumPy 2.3.5 e Matplotlib 3.10.8; a figura dual usa Matplotlib. UDP, adaptador e coletor usam biblioteca padrão. O coletor X9 requer Linux e Python 3.11+. Nenhum instalador é executado pelos scripts.

Na cópia nova, a partir da pasta que contém `GPT2031_R009`:

```bash
python GPT2031_R009/mecanica/modelo_mecanico.py
python GPT2031_R009/mecanica/analisar_comparacoes.py
python GPT2031_R009/dual/estudo_dual.py
python GPT2031_R009/hardware/adaptador_telemetria.py
```

Para outra realização UDP, usar uma saída inexistente:

```bash
python GPT2031_R009/rede/ensaio_udp.py --output execucao_nova
```

Esse comando emite por 16 segundos em localhost. `replay_e_verificacao.py` e `auditoria_validade_ativa.py` apontam para os registros originais de `execucao_01`. Para analisar uma nova realização, adaptar explicitamente a origem em uma cópia versionada e registrar a alteração. Executar esses scripts sem alterar a origem reproduz a análise dos registros originais, não dos novos.

Não conectar o controlador experimental a atuadores: o relatório preserva uma falha de validade durante uso e uma divergência de verificação de geração entre receptor e replay. O pedido X9 solicita fechá-las em software antes de qualquer extensão física.

`verificar_integracao.py` confere cruzamentos dos resultados e os hashes dos três arquivos ZIP anteriores quando presentes ao lado da pasta R009. A ausência desses ZIPs fará as verificações históricas falharem; isso não deve ser confundido com falha do modelo.

## Dados completos e edição pública

O pacote integral contém todos os CSV/JSONL gerados, versões anteriores preservadas, notas, figuras, verificações e proveniência privada de roteamento. O manifesto lista cada arquivo por tamanho e SHA-256. Caches `.pyc` não são fontes ou dados do ensaio e ficam fora do pacote; resultados e falhas não são filtrados.

A edição pública apresenta os textos próprios, código, configurações, resumos, verificações e figuras vetoriais. O arquivo integral foi disponibilizado na bancada BVG e aos destinatários do pedido X9, sem publicar locadores privados no Git. Essa distinção é de distribuição de arquivos, sem seleção de casos favoráveis nos resultados originais.

Tempos de rede e de CPU não são reproduzíveis byte a byte entre máquinas. A realização original permanece disponível; replays e comparações devem declarar qual realização utilizam. Os dados sintéticos determinísticos conservam semente e parâmetros. Nenhum gráfico ou teste substitui medições de consumo de inferência, calibração de sensores ou validação mecânica.
