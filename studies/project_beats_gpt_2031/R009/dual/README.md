# Bancada dual R009

Entradas e hipóteses: `configuracao_dual.json`.

Reprodução: `python GPT2031_R009/dual/estudo_dual.py` (Python 3 e matplotlib).

Análise: `../notas/dual.md`. Resultados/checagens: `resultado_dual.json`. Os CSVs preservam todos os passos, tarefas, casos de energia, zonas térmicas e amostras de aprendizagem. Gráfico: `orcamento_aprendizagem.png` ou `.svg`.

Executado: escalonamento sintético, balanços condicionais e identificação ARX/RLS com dados sintéticos. Não executado: LLM, dois agentes de inferência, controle de robô ou medição de watts. Os tempos registrados do laço RLS são tempos da CPU deste executor; não estimam consumo elétrico de um chip futuro. Tempos de autonomia pressupõem potência, isolamento, disponibilidade e dependências especificados no modelo.

Este diretório não modifica R008 e não autoriza aprendizagem, inferência ou movimento nos estados que os proíbem. A curva mecânica de alguns eixos da bancada paralela não é utilizada como potência total de marcha.
