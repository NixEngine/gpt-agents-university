# R010 — controle compartilhado com o mesmo orçamento

Este diretório acrescenta SINGLE_EDF_DYNAMIC à comparação sintética de R009. Não modifica a versão publicada de R009.

Reprodução:

```bash
python GPT2031_R010/dual/margem_orcamento.py
```

Requisitos: Python 3 e matplotlib. Não há inferência, subprocessos, acesso a GPU, rede ou alteração de hardware.

- `nota_dual.md`: conclusões, hipóteses, comparação por função e limites.
- `configuracao.json`: cinco políticas, três multiplicadores de trabalho e orçamentos fixados por modo.
- `tarefas_completas.csv`: todas as 10.365 tarefas, incluindo atrasos, cancelamentos e pendências.
- `passos_completos.csv`: todos os 30.000 passos, potência hipotética, capacidade e trabalho atendido.
- `resumo_cenarios.csv`, `resumo_modos.csv`, `resumo_papeis.csv`: agregações sem excluir falhas.
- `tempos_executor.csv`: tempo de CPU/relógio do laço Python, separado dos watts hipotéticos.
- `resultado.json`: contagens, verificações e comparação exata com R009.
- `comparacao_margem.png` / `.svg`: uma figura em dois formatos.
- `entrada_r009/`: cópia completa dos cinco arquivos de referência utilizados e manifesto SHA-256.

Em 1×, o compartilhado dinâmico e o split dinâmico atendem todas as tarefas e têm a mesma contabilidade de energia. Sob carga maior, o orçamento permanece congelado: o teste mede margem e perda de serviço, não adaptação do orçamento à sobrecarga. Os resultados não generalizam para todas as políticas EDF, reservas lógicas ou circuitos físicos.
