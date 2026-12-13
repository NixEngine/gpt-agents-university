# R008 — Reserva emergencial nas panturrilhas, proteção e prontidão

**Project Beats GPT 2031 · 13/12/2026 · Especificação conceitual autoral.**

## Resultado

A proposta de Júnior pode ser incorporada como dois módulos completos de reserva, um em cada panturrilha, destinados à persistência operacional do agente durante uma emergência. A hipótese desta rodada reserva **20% da energia nominal total da roupagem à soma das duas panturrilhas**, inicialmente 10% por lado. A fração permanece um parâmetro de projeto. Os limites de proteção continuam aplicáveis durante a emergência.

A arquitetura da R006 foi inicialmente ampliada em cinco domínios de armazenamento: pelve, principal direito, principal esquerdo, reserva direita e reserva esquerda. O novo requisito de manter o agente ativo mesmo após perder os sistemas corporais acrescenta um **sexto domínio: a cápsula de persistência, com energia local própria**. O objetivo é manter a continuidade durante trocas e conter o consumo das funções essenciais quando a operação normal deixa de ser sustentável. Os requisitos abaixo são propostas a verificar; esta frente não montou circuitos nem executou ensaios físicos.

## 1. Contabilidade da energia e retirada de membros

Defina a energia nominal total por:

\[
E_T=E_P+E_D+E_E+E_{RD}+E_{RE}+E_C,\qquad E_{RD}+E_{RE}=0{,}20E_T.
\]

| Domínio | Função | Disponibilidade durante a troca |
|---|---|---|
| Pelve, P | Continuidade do barramento essencial e ponte durante transferência | Permanece no corpo |
| Principal direito, D | Operação normal do membro e contribuição ao corpo | Sai com o membro direito |
| Principal esquerdo, E | Operação normal do membro e contribuição ao corpo | Sai com o membro esquerdo |
| Reserva direita, RD | Persistência emergencial, com proteção e controle locais | Sai com a panturrilha/membro direito |
| Reserva esquerda, RE | Persistência emergencial, com proteção e controle locais | Sai com a panturrilha/membro esquerdo |
| Cápsula, C | Computação do agente e vigilância locais após perda das fontes corporais | Permanece com o núcleo computacional, mesmo quando o corpo deixa de fornecer energia |

Como exemplo contábil revisado, **1.000 Wh nominais** poderiam ser repartidos em **80 Wh na pelve, 350 Wh em cada domínio principal, 100 Wh em cada panturrilha e 20 Wh na cápsula**. Os 20 Wh do núcleo são retirados da hipótese pélvica anterior de 100 Wh, mantendo o total. Isso não define geometria, massa, química ou capacidade final. As panturrilhas continuam representando 20% do total; a alocação dedicada à persistência emergencial, contando também a cápsula, passa a 220 Wh, ou 22%. Energia corporal remanescente pode ajudar enquanto seus caminhos estiverem disponíveis, mas não foi antecipadamente incluída nessa alocação.

São seis domínios elétricos, mas a perda mecânica de uma perna pode remover simultaneamente seu armazenamento principal e sua reserva. A separação elétrica não torna os dois fisicamente independentes. Com ambas as pernas retiradas, o corpo precisa da pelve ou de uma fonte externa; nenhuma reserva ausente entra no orçamento disponível. Com todas as fontes corporais indisponíveis, somente a energia local elegível da cápsula pode sustentar o agente.

A reserva pélvica de troca da R006 continua sendo dimensionada pela potência necessária, duração prevista e margem. Sua redução hipotética de 100 para 80 Wh exige recalcular o orçamento de troca: os resultados de duração da referência antiga não podem ser reutilizados sem ajuste. A energia pélvica efetivamente restante pode colaborar numa emergência, mas não deve ser comprometida antecipadamente com duas funções incompatíveis.

## 2. Caminhos de potência propostos

Cada domínio deve conter uma bateria completa, sensores, proteção e um caminho de conexão controlável. As reservas alimentam um **barramento essencial** dedicado a supervisão, computação mínima, comunicação de suporte e condicionamento indispensável. O barramento dos grandes atuadores deve poder ser desconectado sem derrubar esse circuito essencial.

Propõem-se caminhos independentes de conversão/seleção para RD e RE, bloqueio de retorno e limitação de corrente de entrada. O resultado esperado é que uma reserva com falha seja isolada enquanto a outra permanece elegível. A prioridade e o compartilhamento precisam ser especificados; ligar diretamente baterias com estados diferentes não implementa essa política.

O circuito que faz a transferência precisa estar alimentado antes da queda do barramento principal. A pelve fornece a ponte da arquitetura atual. A prontidão inclui o tempo para acordar a reserva, verificar suas condições, preparar o caminho de potência e assumir a carga dentro da faixa de tensão aceita. Um capacitor pode complementar essa ponte, conforme W015, mas seu dimensionamento depende da lacuna e da carga reais.

A cápsula exige entrada corporal com filtragem, proteção e controle de retorno, além de bateria, conversão e supervisão próprias. Sua energia deve permanecer acessível ao núcleo quando um curto ou colapso no tronco exigir a abertura dessa entrada. O núcleo precisa preservar execução mínima do agente, percepção/vigilância e canal de suporte locais; salvar dados e desligar corresponde a outro estado, que não satisfaz por si o requisito de agente ativo. A autonomia da cápsula deve ser medida e modelada separadamente da autonomia sustentada pelas panturrilhas.

A recarga deve ter um caminho e um controle definidos. Um dispositivo que bloqueia retorno na descarga não pode ser contado automaticamente como carregador. Energia regenerativa de atuadores e geração eólica só devem entrar quando a interface permitir sua aceitação na temperatura, tensão e corrente admissíveis. A perda de comunicação de alto nível não deve retirar as proteções locais.

Separação elétrica funcional e isolamento galvânico são decisões diferentes. O projeto posterior deverá examinar retornos, cabos de dados, conversores e conexões térmicas condutoras. A fronteira de isolamento precisa incluir todos os caminhos que realmente existem.

## 3. Manutenção compatível com uso exclusivo em emergência

“Exclusivamente emergencial” deve significar que as reservas não sustentam locomoção, inferência de alto consumo ou tarefas normais enquanto a energia principal está disponível. O contrato deve admitir o próprio consumo de proteção e as atividades limitadas de manutenção que preservam a prontidão.

Proponho três estados de manutenção:

1. **Prontidão:** supervisão ativa na cadência necessária, saída de reserva elegível e dados recentes. Consumo parasita, autodescarga e aquecimento entram no orçamento.
2. **Recarga protegida:** habilitada por condições de célula, temperatura, fonte e corrente. A política mantém uma faixa de prontidão definida por química, vida de serviço e missão; não se presume 100% permanente como regra universal.
3. **Diagnóstico programado:** pequenas verificações de capacidade de entrega, sensores, contato e impedância aparente. Um ensaio profundo de capacidade, quando necessário, ocorre em manutenção com fonte alternativa e protocolo adequado. As duas reservas não devem ser retiradas de prontidão simultaneamente por manutenção automática.

Ciclagem diagnóstica precisa ter um objetivo mensurável. Não se propõe descarga profunda periódica como tratamento genérico de saúde. A configuração de certos medidores exige aprendizado específico: o manual do BQ34Z100-R2 documenta escolha de química e ciclo de aprendizado. Essa preparação deve ser concluída e registrada antes de confiar na estimativa embarcada [BAT-02, BAT-03].

## 4. Grandezas que devem acompanhar cada reserva

| Grandeza | Interpretação operacional proposta |
|---|---|
| SoC | Carga restante estimada em relação à capacidade disponível definida pelo estimador |
| SoH de capacidade | Capacidade estimada sob condições de referência em relação à capacidade de projeto |
| Potência disponível | Corrente/potência que pode ser entregue no estado atual, respeitando tensão, temperatura e limites |
| Energia utilizável | Energia que pode chegar ao barramento antes do limite operacional, já descontadas condições e perdas |
| Impedância aparente | Tendência obtida por observações comparáveis de variação de tensão e corrente |
| Dispersão entre células | Diferenças de tensão e temperatura que podem antecipar a limitação do conjunto |
| Validade da estimativa | Idade da leitura, versão de calibração/modelo, incerteza e condições fora da região caracterizada |
| Histórico | Carga transferida, eventos de proteção, extrema térmica, manutenção e trocas |

Como exemplo de definição concreta, o BQ34Z100-R2 usa um SoH de capacidade calculado a 25 °C e uma taxa de carga definida, enquanto o SoC se refere à capacidade restante prevista. O projeto deve conservar essa definição junto ao número, pois um percentual de saúde não equivale à potência instantaneamente disponível no frio [BAT-02].

O limite inferior da energia disponível, considerando incerteza, deve acionar a transição antes do esgotamento. O orçamento pode usar fatores explícitos de estado de carga, envelhecimento, temperatura e rendimento enquanto não houver curvas medidas, mas cada fator continua sendo uma hipótese. O limiar de descarga operacional deve anteceder o desligamento de última proteção, reservando energia para checkpoint e comunicação final.

## 5. Proteção local e economia de consumo

O **BQ76952** é um exemplo documental de monitor/protetor para 3–16 células em série, com medição, proteção configurável e controle de FETs. Seu datasheet descreve proteção por tensão, corrente e temperatura, diagnóstico e atuação local [BAT-01]. Ele ilustra a função; não foi escolhido como componente definitivo.

Há uma consequência direta para o modo emergencial: em **SLEEP**, permanecem proteções comparadoras e medições periódicas; em **DEEPSLEEP**, FETs, medições e proteções são desabilitados; em **SHUTDOWN**, também se perdem comunicação e estado de registradores. Portanto, o consumo mínimo anunciado para desligamento não representa um BMS fornecendo energia e supervisionando a reserva. A cadência mais lenta de SLEEP deve ser confrontada com os prazos necessários [BAT-01, §§13.3–13.5].

Propõe-se combinar proteção local configurada, elemento de desconexão e proteção de ramo dimensionados, com uma camada supervisória que possa reduzir demandas. O firmware de alto nível não recebe permissão para elevar limites físicos em emergência. Um comando de economia não pode desligar a proteção e continuar usando as células como se estivessem supervisionadas.

**“Corrente baixa” precisa de semântica.** Corrente quase nula é normal na prontidão e no repouso. Se uma carga conhecida está comandada, uma corrente muito menor que a esperada pode sinalizar circuito aberto, falha do conversor, sensor ou conector. Propõe-se então diagnóstico condicionado ao estado e à tensão, sem um disparo universal de subcorrente que rejeitaria o próprio modo econômico. Sobrecorrente de carga/descarga, curto, sobretensão, subtensão e temperatura recebem limites específicos do conjunto.

## 6. Condicionamento térmico mínimo

Uma faixa de operação do componente eletrônico não qualifica a célula, o pack ou seus conectores. Como exemplo concreto, a ficha Molicel P45B v1.4 informa descarga entre −40 e +60 °C e carga entre 0 e +60 °C. Ela não demonstra energia ou potência nominal constante em toda a faixa. A célula aparece aqui somente para mostrar por que os limites de carga e descarga precisam de contratos separados [BAT-04].

O controle deve medir temperatura das células e pontos críticos, validar os sensores e impedir recarga fora da faixa caracterizada. Aquecer antes de carregar é uma ação possível se houver fonte e energia para isso; a rotina deve distinguir a energia externa da retirada da própria reserva.

Em emergência, propõe-se aquecer apenas os volumes necessários ao funcionamento mantido: reservas elegíveis, eletrônica essencial e interfaces cuja operação seja indispensável. Isolamento, acoplamentos passivos e redução das zonas aquecidas devem ser avaliados pelo balanço térmico. Bomba ativa e aquecedor têm consumos próprios. Se o agente computa menos, seu calor dissipado também tende a diminuir; o orçamento precisa recalcular a demanda de aquecimento.

Uma reserva na panturrilha removida perde a contribuição térmica do corpo. Sua supervisão e sua política de repouso devem existir localmente; a qualificação para reconexão exige temperatura, estado e capacidade de potência atuais.

## 7. Requisitos verificáveis propostos

| ID | Requisito | Verificação a preparar |
|---|---|---|
| BAT-R01 | Somar a energia dos seis domínios uma única vez; panturrilhas somadas equivalem à fração configurada do total | Conferir cadastro e balanço, inclusive módulo ausente e energia local da cápsula |
| BAT-R02 | Impedir consumo das reservas por cargas normais enquanto não houver emergência ou manutenção registrada | Ensaiar solicitações de potência em cada estado e verificar corrente real |
| BAT-R03 | Preservar um caminho essencial quando uma reserva ou membro for desconectado | Remoção controlada sob demanda definida; observar tensão e reinicializações |
| BAT-R04 | Manter proteção local durante falha, travamento ou ausência do supervisor principal | Injetar perda de comunicação e observar atuação local |
| BAT-R05 | Recusar carga em temperatura ou condição não permitida pelo pack | Injetar leituras de limites e falhas de sensor; confirmar bloqueio físico do caminho de carga |
| BAT-R06 | Não usar estado obsoleto como energia disponível garantida | Envelhecer dados, mudar temperatura/carga e registrar degradação de confiança |
| BAT-R07 | Garantir transferência dentro da faixa de tensão e prazo das cargas essenciais | Medir pior caso de despertar, pré-carga e conexão, com reserva fria e degradada |
| BAT-R08 | Discriminar repouso econômico de corrente anormalmente baixa sob carga comandada | Ensaiar repouso, conector aberto, carga interrompida e erro de sensor |
| BAT-R09 | Limitar manutenção a uma reserva por vez e manter prontidão restante suficiente | Simular solicitação simultânea e chegada de emergência durante diagnóstico |
| BAT-R10 | Desconectar um ramo defeituoso sem alimentar a falha pelo ramo saudável | Injetar falhas representativas em bancada apropriada e medir corrente de retorno |
| BAT-R11 | Transicionar antes da última proteção e preservar energia de finalização | Ensaiar SoC/SoH/incerteza variados e queda súbita da energia principal |
| BAT-R12 | Contabilizar consumo de proteção, conversores, aquecimento, comunicação e partida | Medir cada regime e integrar energia na mesma janela temporal |
| BAT-R13 | Manter agente e vigilância na cápsula após abertura de todos os caminhos corporais | Interromper as fontes externas em condição de ensaio e medir continuidade, resposta e autonomia local |
| BAT-R14 | Conter falha na entrada corporal sem consumir a energia da cápsula no defeito | Verificar bloqueio, limite de corrente, referências e caminhos alternativos de retorno |

Esses critérios ainda não têm tolerâncias finais de tensão, temperatura, corrente ou tempo. Os valores devem vir do conjunto selecionado, da função e de medições em bancada. A verificação de falhas de alta energia exige um arranjo de ensaio próprio; esta nota especifica o resultado observável, sem instruções de provocação de falhas em um pack real.

## 8. Fontes e alcance da leitura

- **R006:** leitura dirigida do relatório local de pelve e membros: arquitetura, transferência, orçamento de reserva, interfaces térmicas e requisitos. A R006 permanece inalterada.
- **BAT-01:** Texas Instruments, [BQ76952 datasheet, SLUSE13B, revisão novembro de 2021](https://www.ti.com/lit/ds/symlink/bq76952.pdf). Página inicial e leitura dirigida das seções 11 e 13; não lido integralmente.
- **BAT-02:** Texas Instruments, [BQ34Z100-R2 Technical Reference Manual, SLUUCO5A, agosto de 2023](https://www.ti.com/lit/ug/sluuco5a/sluuco5a.pdf). Consultados os itens 2.1.2, 2.2.13 e 11.3; leitura dirigida, não integral.
- **BAT-03:** Texas Instruments, [BQ34z100-R2 Configuration Guide, SDAA281, julho de 2026](https://www.ti.com/lit/an/sdaa281/sdaa281.pdf). Localização e leitura dirigida de ChemID. Sua seleção/configuração não foi realizada.
- **BAT-04:** Molicel, [INR-21700-P45B Product Data Sheet, v1.4](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.4_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf). Consultada a tabela da página única; curvas gráficas não foram digitalizadas nem usadas em cálculos.
- **BAT-05:** Texas Instruments, [BQ34Z100-R2 datasheet, SLUSF37, dezembro de 2022](https://www.ti.com/lit/ds/symlink/bq34z100-r2.pdf). Conferidas identificação, função e opções de alimentação/modos; não selecionado para o projeto.

As propostas de arquitetura, manutenção e requisitos acima são inferências de engenharia para esta bancada, fundamentadas nas funções e nas limitações documentadas. Não constituem especificações de um pack construído, escolha de química, promessa de autonomia ou validação do comportamento de um agente.
