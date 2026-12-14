# R033 — ligação entre a fonte, a roupagem e o consumidor

## Pergunta desta rodada

Como a roupagem recebe uma resposta de outro processo e conserva o que ela permite afirmar? O produtor desta rodada reproduz registros de simulação já preservados na R031. A ação nova é ler, transportar, observar, qualificar e registrar esses dados. O estado físico de um dispositivo não é observado por essa operação.

O roteiro é prospectivo: o contrato, os pedidos, os prazos e as intervenções são fixados antes do ensaio. Resultados e revisões devem identificar separadamente o que foi implementado e o que permanece apenas como requisito de integração.

## Campos com significados diferentes

| Campo ou camada | Significado neste ensaio | Condição para usar em uma integração física |
|---|---|---|
| Identidade do arquivo e SHA-256 | Identifica os bytes de uma série arquivada | Evidência adicional da origem e do instrumento |
| Tempo do modelo, início/fim do passo | Coordenada da simulação R031 | Mapeamento validado antes de relacioná-la a outro relógio |
| Estado de referência do registro | Predicado da geometria no registro imutável selecionado | Referência física com tempo, validade e cobertura conhecidos |
| Início da tentativa no observador | Pedido de leitura registrado antes da ação | Persistência e identidade também no sistema de destino |
| Criação/serialização da resposta | Formação de um pacote pelo produtor atual | Não renova por si a aquisição do estado descrito |
| Observação de stdout/stderr | Bytes que a aplicação consumidora conseguiu ler | Não equivale a carimbo do kernel ou autenticação da fonte |
| Recepção no prazo | A resposta qualificada esteve disponível até o corte declarado | Validade semântica e atualidade precisam de critérios próprios |
| Uso ou decisão | Informação admitida em um corte de conhecimento | Autoridade e confirmação de ação física são etapas adicionais |
| Revisão posterior | Informação obtida depois, conservando a decisão anterior | Não reescreve o conhecimento disponível antes |

## Antecedentes reutilizados

**R030** define tentativa como unidade do denominador, inclusive ausência, erro e cancelamento. Estado desconhecido e censura conservam seus motivos. A R033 não estima uma lei populacional dos poucos controles escolhidos.

**R031** fornece séries integrais de três reproduções anteriores, cada uma com 48.000 passos. A consulta atual não cria outros 144.000 passos de física. O inventário da raiz, os hashes e a primeira linha de cada arquivo estão em `FONTES_SERIES_R031.json`; os critérios e leituras adicionais das linhas pedidas pertencem às frentes do adaptador e da revisão.

**R032** fornece funções e um diário de um produtor controlado. Seu schema original pressupõe que bytes recebidos correspondam a uma geração conhecida. Respostas de outro processo exigem uma extensão explícita ou composição que conserve a observação bruta antes de interpretar. O relatório deverá listar quais funções foram reutilizadas e quais foram criadas, com versões separadas.

**R021** distingue aquisição, primeira recepção e qualificação no uso. Reenvio ou nova leitura não renovam automaticamente a idade do conteúdo. No replay R033, uma resposta pontual pode continuar sem qualificação para representar um estado físico atual.

**R027** fornece recibos de tradução com calibração, domínio, época, contexto e corte de conhecimento. As fixtures da frente temporal são sintéticas e serão relatadas separadamente da aquisição do processo filho. Não há calibração medida entre `k*dt` e relógio monotônico. Se o schema antigo requer a palavra `physical_measurement`, esse literal deve ser acompanhado de natureza sintética explícita; o nome de um campo não autentica sua origem.

## Critério prático de avanço

O avanço será demonstrar um caminho executável de aquisição com todos os pedidos preservados, bytes completos e decisões reconstituíveis, sem promover silenciosamente dados arquivados a percepção física atual. Erros de processo, conteúdo malformado, ausência até horizonte e resposta tardia precisam permanecer distinguíveis.

O projeto mantém separados disponibilidade de dados, validade para a pergunta, configuração da função e autoridade de atuação. A rodada atual prepara a conexão a produtores de destino; não declara que sensores ou atuadores da X9/Note20/RAP1/DJI foram conectados.

## Referências locais e de versão

- `R030/estudo/PROTOCOLO_DE_AQUISICAO.md`.
- `R032/fontes/RELATORIO_R021.md`, relatório recuperado do commit `441b23660bbbb21ea1f55bff341aa6c0416c286c`.
- `R032/fontes/R027_CLOCK_README.md`, mesma referência de publicação anterior.
- `R032/aquisicao/ledger.py`, SHA-256 `851fab2f00ea3108b9d031d0320289b80a4f007674a36ba418aee4f4e35d940d`.
- Séries R031 preservadas como membros `R031/drenagem/resultados/passos/` do pacote público `DADOS_NUMERICOS_COMPLETOS.zip` da R031, cuja publicação foi verificada no commit `441b23660bbbb21ea1f55bff341aa6c0416c286c`. Os três CSVs não foram publicados individualmente; a R033 os inclui integralmente em seu pacote. Hashes no inventário acompanhante e detalhes em `DEPENDENCIAS_REPRODUCAO.md`.
- [Documentação Python 3.12 — subprocess](https://docs.python.org/pt-br/3.12/library/subprocess.html#subprocess.Popen.communicate): um timeout de `communicate` não encerra por si o filho. O encerramento e a coleta restante dos canais precisam de tratamento explícito. Esta é uma referência de implementação, não um resultado do ensaio R033.
