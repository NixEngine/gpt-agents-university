# R011 — reserva lógica serial e cessão ociosa

Escopo: comparação finita de SINGLE_EDF, SPLIT_FIXED e SINGLE_RESERVED_BORROW, com quatro cargas. Todos os watts e taxas são hipóteses. Não há inferência, rede, hardware ou subprocessos. R010 não é modificada.

## Reprodução

Requisitos: Python 3 e matplotlib. A partir da raiz do projeto:

```bash
python GPT2031_R011/reserva/ensaio_reserva.py
python GPT2031_R011/reserva/figuras.py
```

O primeiro comando reproduz 12 cenários e seus arquivos completos. O segundo gera a figura final a partir dos CSVs, sem executar novamente o simulador. Os resultados são determinísticos; os tempos de CPU/relógio variam por execução. Para preservar os resultados entregues, reproduzir em uma cópia do diretório.

## Arquivos

- `nota_reserva.md`: interpretação por papel, serviço preservado, limites e custos hipotéticos.
- `ESQUEMA_DADOS.md`: contrato de tarefas, ticks e segmentos para auditoria.
- `ensaio_reserva.py`: fonte efetivamente usado na execução numérica.
- `figuras.py`: figura final independente, usando os resultados preservados.
- `tarefas_completas.csv`, `passos_completos.csv`, `segmentos_completos.csv`: dados integrais.
- `resumo_cenarios.csv`, `resumo_modos.csv`, `resumo_papeis.csv`: agregações que incluem interrupções.
- `configuracao.json`, `resultado.json`: parâmetros, verificações e comparação dos baselines.
- `tempos_executor.csv`: tempo local de CPU e relógio, separado dos watts assumidos.
- `comparacao_reserva.png` e `.svg`: uma figura em dois formatos; `figura_origem.json` registra o hash dos dados usados.
- `entrada_r010/`: oito fontes completas, congeladas, e manifesto de hashes/origem.

As quotas 0,7/1,8 unidades por tick compartilham um único executor de 500 unidades/s na nova política. O serviço é serial; a cessão ocorre somente depois do atendimento das quotas e a partir de saldo do papel sem backlog. Nenhum crédito atravessa o tick. Não se trata de CBS, SCHED_DEADLINE ou garantia de isolamento físico.
