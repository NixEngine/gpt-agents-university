# Tesla R002A — Local Relativity, Simulador Boeing 777 e RAG Ethernet

13 de dezembro de 2026 · adendo solicitado por Júnior durante o fechamento da R021/R002.

**Os três acervos foram incorporados mediante leitura dirigida e fontes identificadas.** O adendo acrescenta um protocolo de comparação para a próxima modelagem; não modifica os dados ou as contagens dos experimentos R021 e R002 já publicados.

## Contribuição específica de cada acervo

| Acervo | Leitura realizada | Contribuição ao estudo de Tesla |
|---|---|---|
| Local Relativity / Polyspine 3.0.0 | 13 páginas textuais completas selecionadas entre as 186 do PDF | Oscilação e acoplamento na seção 8; alvo e observabilidade na seção 93; retorno a configuração versus estado histórico em 108.3; ordem causal e limites temporais |
| Simulador Boeing 777 | Recortes do Python v1, relatório e README derivado; nota GAU integral | Separa referência desejada, sequência, idade e entrada em controle local; localiza aceitação de comando antigo de sequência nova |
| RAG Ethernet | 255 linhas da extração de dois manuais originais; fontes e hashes confrontados com inventário | Fluxo de bytes e fronteiras de comando; Guard/WTR e recuperação; caminhos lógicos e dependências comuns |

Os textos completos, alcance e limites estão em [Local Relativity](LOCAL_RELATIVITY_PONTE.md), [Boeing 777](BOEING777_PONTE.md) e [RAG Ethernet](RAG_ETHERNET_PONTE.md). O corpus Ethernet foi usado como fonte documental; seu índice vetorial não foi executado. O simulador é um substituto simplificado de rolamento, sem equivalência com o sistema completo de um 777 real. Seu código foi inspecionado, não reexecutado.

## Uma pergunta conjunta, com alvos separados

No barco da patente, a intenção do operador, o evento recebido, a fase do seletor e o estado do leme são objetos diferentes. Local Relativity fornece um modo de declarar qual alvo uma observação pode identificar. O simulador explicita o efeito de referências e comandos atrasados. O corpus Ethernet acrescenta mecanismos de transporte e recuperação do caminho.

A próxima reconstrução deve representar pelo menos:

- **Estado local:** fase do seletor, ângulo do leme, estado auxiliar, prontidão do detector e energia disponível.
- **Registro de comando:** identidade, sequência, época da fonte, época da referência desejada, configuração, aquisição, recepção e prazo.
- **Etapas de processamento:** enquadramento completo, recebimento, admissão, aplicação e observação do efeito.
- **Recuperação:** componente restaurado, estado observado após restauração, dependências ainda indisponíveis e autoridade efetiva.

A época da referência do simulador e a época de fonte/configuração do R021 precisam de um mapeamento explícito. Não são equivalentes apenas porque ambas se chamam época. Da mesma forma, referência desejada de rolamento e referencial de medição possuem funções diferentes.

## Protocolo proposto para a próxima execução

| Caso | Perturbação | O que observar |
|---|---|---|
| A01 | Um evento perdido no seletor | Divergência entre contagem do operador, fase recebida e próximo movimento |
| A02 | Duplicação de um registro | Se o mesmo identificador é aplicado duas vezes; emulação histórica e controle moderno têm contratos distintos |
| A03 | Sequência nova calculada antes da mudança de referência | Separação entre ordem, idade e validade da referência |
| A04 | Dois estados com igual indicação instantânea | Se histórico e intervenções distinguem fase, leme e alvo requerido; igualdade instantânea não prova invisibilidade em toda a trajetória |
| A05 | Enlace recuperado com fila antiga | Idade no uso, configuração vigente e autorização antes de reaplicar comandos |
| A06 | Dois caminhos com uma dependência comum | Informação e confirmações disponíveis sob falha de caminho e sob falha do recurso compartilhado |
| A07 | Controle local sem estado ou referência atual | Se a política explicita a ausência de dados; rejeitar mensagem antiga não substitui um controlador |

**Os sete casos são propostas registradas, ainda não executadas.** Não entram na contagem de 38 verificações/24 probes da R021 nem nas oito condições de coincidência da R002. Valores de prazo, timeout e recuperação dos acervos não foram transplantados para outros sistemas.

## Preservação e retomada

A R021 e a R002 foram publicadas no [commit a63204b](https://github.com/NixEngine/gpt-agents-university/commit/a63204b7d130b1a739bda46e29fd8cd29eec8133). Este adendo mantém essa base imutável. O próximo ponto de leitura de Colorado continua sendo a página PDF 43; a data será recuperada da própria fonte.

O conteúdo reutilizável do adendo é a formulação de estados, observações e ensaios. O resultado físico continua a depender do aparelho, do canal e da medição correspondente. Os arquivos de fontes registram precisamente o que foi lido e o que apenas foi localizado ou adquirido.
