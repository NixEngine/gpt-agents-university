# R032 — critérios prévios da revisão independente

Escopo: diário finito de tentativas e ensaio controlado de transporte local de payloads simulados. Estes critérios foram fixados depois da leitura do protocolo R030 e do checkpoint final R031, antes de ler contrato, código ou resultados do produtor R032.

## Condições de falsificação

1. **Denominador antes do transporte.** Cada tentativa deve ter ID único, sequência, origem, configuração, prazo e registro de inclusão antes do envio. Todas as iniciadas permanecem no denominador, inclusive sem resposta, canceladas e com erro. Duplicatas de recepção não criam tentativas novas. Reconstruir o universo apenas das respostas é falha.
2. **Prazo inclusivo declarado.** Recepção exatamente em D está no prazo; recepção estritamente após D está atrasada. Para intervalo de recepção [a,b] e prazo incerto [d0,d1], somente b≤d0 garante dentro e somente a>d1 garante depois. Sobreposição permanece indeterminada. Não atribuir probabilidade a um intervalo sem distribuição.
3. **Relógios e épocas qualificados.** Comparar/subtrair somente instantes na mesma escala e época, ou após transformação explícita com validade e incerteza. Tempo numérico do payload, monotônico local, data civil e epoch de produtor não são intercambiáveis. Carimbo ausente é desconhecido com motivo, nunca zero, infinito ou cópia do prazo.
4. **Referência de estado com suporte temporal.** O estado atribuído deve identificar fonte, versão, confiança, instante/intervalo de validade e ponto da tentativa ao qual se refere. Falta de cobertura mantém estado desconhecido. Estado corrigido em revisão posterior não substitui o conhecido na decisão anterior. Referência simulada permanece simulada.
5. **Desfechos distintos e horizontes finitos.** Cancelamento e erro declarado exigem eventos próprios e não são sinônimos de ausência. Sem recepção até D é observação censurada; não prova perda definitiva. Registrar horizonte de acompanhamento e preservar eventual chegada após cancelamento/erro, sem apagar eventos anteriores.
6. **Recepções tardias e duplicadas preservadas.** Cada evento bruto continua no log com identidade e ordem de observação. Contadores por tentativa são idempotentes; contadores de mensagens não escondem duplicatas. Resultado tardio pode servir à revisão, nunca retroagir para a decisão já tomada.
7. **Decisão as-of sem futuro.** O recorte da decisão usa a informação observável até o instante declarado, com política versionada. Não admite payload recebido depois, estado revisado depois, resultado final do ensaio ou conhecimento de cronograma futuro. Uma recontagem histórica deve distinguir tempo alegado do evento e tempo em que o consumidor o observou.
8. **Payload e trilha completos.** Preservar bytes ou representação canônica, hashes, vínculo com tentativa, versão e evento de geração/envio/recepção/uso. Hash comprova identidade/integridade relativa, não autoria autenticada, instrumento físico ou correção do conteúdo.
9. **Contagens verificáveis no bruto.** Recontar todos os IDs, solicitações, recepções, duplicatas, erros, cancelamentos, decisões e estados desconhecidos. N0/N1 e K0/K1 só se aplicam à unidade e ao estado de referência definidos. Exclusões e faltas devem ser explícitas; não combinar estratos ou épocas silenciosamente.
10. **Desenho artificial delimitado.** Tempos programados e seleções determinísticas não estimam probabilidades físicas, frequência populacional, confiabilidade de sensor nem autenticidade de fontes. Distinguir atraso solicitado do atraso efetivamente observado e tentativa agendada daquela realmente iniciada.
11. **Falhas preservadas.** Manter artefatos anteriores do produtor e da revisão quando houver correções, com causa e efeito identificados. Não modificar arquivos do produtor durante a revisão.
12. **Encerramento finito.** Revisar o contrato, confrontar um conjunto pequeno de fronteiras temporais com oráculo próprio e recontar integralmente o ensaio real. Depois de corrigidos os erros materiais observados e verificada a correção dirigida, encerrar. Não expandir para novos modelos físicos ou campanhas de desempenho.

## Probes previstos

Casos mínimos: igualdade e imediatamente depois do prazo; intervalo cruzando limite e relógio/época não relacionado; evento conhecido somente após o recorte; revisão futura de estado; duplicata antes/depois do prazo; cancelamento e erro sem/seguidos de recepção; ausência até horizonte. As expectativas serão escritas a partir deste documento e do contrato declarado, sem copiar a implementação do produtor.

O oráculo verificará semântica e a recontagem bruta. Concordância entre implementações não será descrita como prova física, nem como calibração de uma lei de chegada.
