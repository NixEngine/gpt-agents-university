# R011 — reprodução

Utilizar uma cópia de trabalho do pacote completo. Os arquivos originais entregues permanecem como referência; os comandos regeneram resultados na cópia.

Na raiz `GPT2031_R011`:

```bash
python3 reserva/ensaio_reserva.py
python3 reserva/figuras.py
python3 revisao/auditoria_segmentos.py
```

O primeiro comando simula 12 cenários, sem rede, subprocessos, GPU, inferência ou alteração do sistema. Usa os oito arquivos preservados em `reserva/entrada_r010/`, sem buscar fontes externas. O segundo lê os CSVs para a apresentação gráfica revisada. O terceiro reconstrói serviço e verificações a partir dos segmentos, sem usar a decisão do escalonador como resposta pronta.

Python executa a simulação com biblioteca padrão; matplotlib gera as figuras. Não há instalação automática de dependências. Os resultados determinísticos devem corresponder; tempos de CPU e relógio refletem a nova execução. As etiquetas em watts são parâmetros de contabilidade e não configuram recursos do computador.

`MANIFESTO_COMPLETO.json` e `SHA256SUMS.txt` preservam o inventário integral. `PUBLICACAO.json` identifica o subconjunto público; a reprodução e a auditoria dos dados entregues exigem o pacote completo. O cálculo de capacidade em `notas/capacidade_analitica.csv` é uma condição necessária contínua, não substitui verificar os prazos das tarefas.
