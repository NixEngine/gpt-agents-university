# Project Beats GPT 2031 — R003 pública

Esta edição reúne nosso trabalho original: relatório, propostas de geometria e rede térmica, cadernos públicos, desenhos vetoriais, tabelas, configurações e programas reproduzíveis. O relatório principal é [Project_Beats_GPT_2031_R003_Geometria_e_Rede_Termica.md](Project_Beats_GPT_2031_R003_Geometria_e_Rede_Termica.md).

O [adendo de isolamento e colmeia](Project_Beats_GPT_2031_R003_Adendo_Isolamento_Colmeia.md) incorpora a camada isolante, a colmeia estrutural como radiador em módulo separado das turbinas e a circulação natural de ar por efeito chaminé.

## Estado dos estudos

- **W003:** orçamento condicional de degelo por zonas; 96 cenários, três sensibilidades, quatro fases por cenário e dois pontos adicionais com fontes térmicas distintas. A supervisão é uma função demonstrativa sem conexão com hardware.
- **W004:** sensibilidade hidráulica ideal à dilatação e à mudança do raio, sob as hipóteses explícitas de seu modelo.
- **W005:** 270 cenários estacionários de isolamento, pontes térmicas e distribuição do calor residual. Os parâmetros são hipóteses, sem seleção de produto.
- **W006:** nove situações de pressão motriz por convecção natural; vazão e capacidade térmica não foram calculadas.
- **Geometria e materiais:** opções para bancada, sem protótipo fabricado, curva medida ou qualificação de operação polar.

Os balanços e transições foram conferidos internamente. Essa conferência verifica implementação e consistência das hipóteses; não substitui validação experimental independente. Os documentos consultados tiveram conferência interna de escopo. **Originais privados e seus recibos não integram esta edição.** As referências públicas mantêm seus links e a indicação do alcance da leitura.

## Reprodução e navegação

Consulte [modelo/README.md](modelo/README.md) para W003 e [modelo_passivo/README.md](modelo_passivo/README.md) para W004. Os scripts de cálculo usam a biblioteca padrão; os geradores gráficos declaram suas dependências. Esta seleção contém apenas arquivos UTF-8, com figuras SVG. Os programas gráficos podem gerar PNG localmente, mas esses binários não acompanham a edição.

Os novos estudos estão em [modelo_isolamento/README.md](modelo_isolamento/README.md) e [modelo_pressao_natural/README.md](modelo_pressao_natural/README.md).

O manifesto lista os arquivos próprios distribuídos, seus tamanhos e hashes. O relatório de seleção contém somente contagens. A edição é versionada junto aos arquivos da bancada.
