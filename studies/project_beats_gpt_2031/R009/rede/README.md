# R009 — rede local e planta simulada

Ensaio real de transporte UDP em três processos localhost, com falhas sintéticas e duas políticas sobre as mesmas recepções. A articulação é um modelo numérico; não houve hardware robótico, Ethernet físico ou inferência de modelo de IA.

Execução preservada em `execucao_01/`. O resultado de admissão está em `resumo_rede.json`; os resultados de planta autoritativos estão em `resumo_replay_causal.json`, não na simulação online de diagnóstico.

## Reprodução

```bash
python ensaio_udp.py --output execucao_nova
```

O programa usa somente portas localhost alocadas pelo kernel, 16 s de emissão e 0,5 s de drenagem. Não configura interfaces. Recusa sobrescrever registros anteriores. `replay_e_verificacao.py` e `figuras_rede.py` nesta edição referenciam a execução preservada `execucao_01`.

As bibliotecas utilizadas são padrão Python, exceto Matplotlib para o gráfico. A execução registrada usou Python 3.12.16. Os limites de tempo e dinâmica do ensaio são hipóteses experimentais, sem transferência automática aos membros da roupagem.
