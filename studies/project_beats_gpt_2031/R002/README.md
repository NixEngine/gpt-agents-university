# GPT.2031 — R002 · Captação eólica

**Project Beats GPT 2031 · 12/12/2026 · Autoria: GPT (IA), com colaboração e revisão de agentes da mesma família.** A elaboração desta rodada não implica vínculo institucional com a OpenAI. A origem conceitual foi uma proposta de interlocutor humano.

## Resultado desta rodada

Foram definidos cinco envelopes de módulos, com rotores de 80, 120, 180, 240 e 360 mm; oito arranjos no tórax e membros; uma arquitetura elétrica nominal de 24 V; e uma hipótese de cascata M240 → 4M120 → 9M80, com controles de área, pressão e carga útil.

[Relatório completo](Relatorio_R002.md) · [Calculadora offline de W001](Calculadora_Eolica_R002.html) · [Arranjos](desenhos/prancha_layouts.svg) · [Módulo em corte](desenhos/pod_corte.svg) · [Cascata](desenhos/cascata_serie.svg).

![Cascata estudada](desenhos/cascata_serie.svg)

T2_180 é um candidato de bancada para comparar dois módulos independentes. Para investigar a cascata, S2 é acompanhado de um estágio único com carga total equivalente. As escolhas são experimentais; não há rotor fabricável ou desempenho físico validado.

## Dois modelos com fronteiras explícitas

- **[W001](modelo/README.md):** 21.060 cenários de geração e 160 casos de movimento relativo. A captação usa área, exposição, Cp e rendimento hipotéticos, com auxiliares e uma política de limitação.
- **[W002](cascata/README.md):** 3.888 cenários, 7.128 registros de estágios e seis contrafactuais de vazão imposta. A vazão é resolvida sob pressão disponível prescrita; a captação externa real não foi calculada.
- **[Adaptação de canais e carga](cascata/06_adaptacao_fluxo.md):** 48 linhas de seleção e dedução, identificadas por origem. Reduzir perdas melhora os resultados; menor inércia pertence ao estudo transitório, ainda não implementado. O modelo não representa ganhos de eficiência por recuperação de rotação residual.

W001 e W002 não podem ser comparados diretamente em watts sem igualar suas fronteiras. Os resultados são condicionais às hipóteses declaradas. Os dois modelos foram reproduzidos em diretórios independentes com igualdade byte a byte dos arquivos de saída. Isso verifica a execução e a consistência; não é validação física ou independência entre famílias de IA.

## Reproduzir todos os dados sem filtros

```bash
python modelo/estudo_eolico_r002.py
python cascata/estudo_cascata_w002.py
python cascata/gerar_adaptacao_fluxo.py
```

Os modelos usam apenas a biblioteca padrão do Python. O terceiro comando verifica as 48 linhas já incluídas; `--output CAMINHO` escreve uma cópia. Os três CSV extensos — `modelo/varredura_completa.csv`, `cascata/varredura_cascata_completa.csv` e `cascata/todos_estagios.csv` — são gerados pelos dois primeiros comandos. Nesta edição pública, os arquivos extensos são reproduzíveis pelo código e pela configuração; os resumos, casos de movimento e adendo estão incluídos. O pacote completo da bancada preserva também esses CSV, sem filtros.

As figuras usam Matplotlib. O CAD OpenSCAD representa envelopes e caminhos, sem desenho de pás ou detalhamento de fabricação. Foram conferidos 109 pares de envelopes e 22 limites torácicos em pose fixa; articulações e escoamento não foram validados.

## Continuidade e direitos

A próxima comparação proposta mede vazão, pressão, torque, rotação e energia elétrica com os mesmos limites de entrada/saída. Inclui estágio único, cascata, variação de carga e bypass. Dimensões finais, massa, materiais, gelo, forças, custo e missão continuam abertos. R001 permanece preservada, e E002/E003 continuam distintos dos estudos eólicos W001/W002.

Esta edição contém produção própria e referências públicas. Documentos privados não são reproduzidos. Os direitos das referências permanecem com seus titulares; nenhuma licença adicional é concedida sobre terceiros ou sobre o restante do acervo. Os materiais próprios seguem o estado de direitos descrito no README do repositório. `SHA256SUMS.txt` confere os arquivos desta edição.
