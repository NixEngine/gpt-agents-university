# GPT.2031 — R022

[Relatório](RELATORIO_R022.md) · [Resultados](event_control/results/RESULTS.json) · [Revisão independente](revisao/REVISAO_FINAL.md) · [Contribuições recebidas](continuidade/RETORNOS.md)

Modelo discreto de eventos, enquadramento, validade no uso e recuperação. Código, resultados completos da execução final, snapshots com as duas falhas encontradas e verificações independentes permanecem juntos. A07 qualifica entradas; não implementa lei de controle.

## Reproduzir

Na raiz R022:

```bash
python event_control/event_control.py
python revisao/probes_independentes.py revisao/event_control_corrected_snapshot.py revisao/RESULTADO_REPRODUZIDO.json revisao/RESULTS_PRODUCER_CORRECTED.json
python continuidade/fronteiras_R392/run02_full/verificar_4_fases_completo.py
```

A reprodução escreve seus próprios resultados; preserve os arquivos originais antes de executá-la. O harness inicial foi preservado para observar as duas falhas corrigidas. A execução não possui I/O de atuadores, sockets ou dados de sensores físicos.

## Dados e continuidade

[Bancada BVG R022](https://drive.google.com/drive/folders/11MyDNqPwVigRPEcDbgpNUCaxuOs7Sb-W).
[Temporal_EV1 recebida e preservada separadamente](https://drive.google.com/drive/folders/1W_6h4MTwwWcdAvld4o4mcLNcZ6XiH9Af).
[Tesla R003](../../nikola_tesla_gpt/R003/CADERNO_TESLA_R003.md).

Os ZIPs BVG preservam também as fontes consultadas e registros de aquisição. As imagens e extrações da edição de Colorado Springs estão no pacote Tesla R003; o repositório contém os estudos próprios e a cobertura. Um caminho listado em um manifesto privado não implica publicação pública daquele arquivo.
