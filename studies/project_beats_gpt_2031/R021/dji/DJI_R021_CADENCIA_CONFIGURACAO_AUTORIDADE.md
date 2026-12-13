# DJI R021 — cadência, configuração e autoridade no uso

13 de dezembro de 2026. Pesquisa dirigida de documentação primária; nenhum dispositivo conectado ou comandado.

## O que foi consultado

A página Android de `IVirtualStickManager` exibe MSDK v5.21.0. Foram lidos o bloco de habilitação, a alternância de modo avançado, envio de parâmetros, listeners e enums de autoridade. A referência recomenda envios de 5–25 Hz; no modo avançado, os sticks ordinários deixam de governar os parâmetros. O suporte a obstáculos depende da combinação de modos, modelo e firmware; não é uma propriedade uniforme de toda a frota. A página lista eventos que devolvem autoridade ao controle remoto, incluindo mudança de modo, pausa, retorno e bateria baixa. [D1]

A referência iOS legada descreve outra condição importante: reconectar restaura padrões de modo vertical, roll/pitch, yaw e coordenadas. Também descreve uma possível interpretação de conexão interrompida quando a cadência de comandos é insuficiente, com voo pairado até o próximo comando. Esse texto não estabelece aqui um timeout numérico universal e não deve ser estendido a qualquer produto ou modo. [D2]

O tutorial de 2024 foi localizado por busca, mas sua abertura não devolveu corpo legível. Sua passagem indexada foi usada apenas como indicação documental; o fundamento principal acima é a referência atual e a referência legada identificadas.

## Inferências de projeto para a roupagem

As propostas abaixo são nossas; não descrevem implementação interna de aeronaves DJI.

1. **Cadência de envio é um contrato diferente da idade do dado.** Enviar repetidamente um comando a uma taxa adequada não faz sua observação de origem ficar mais recente. Os 5–25 Hz da interface não revelam a frequência dos controladores internos nem um limite de idade para toda função.
2. **A configuração faz parte do significado.** Uma mesma tripla numérica pode representar grandezas diferentes conforme modo e sistema de coordenadas. O identificador de configuração usado no gate R021 precisa referenciar valores concretos; um rótulo opaco sozinho não prova que o dispositivo está naquele estado.
3. **Reconexão exige requalificação.** A advertência da interface legada motiva manter uma epoch de conexão/configuração e recuperar o estado efetivo antes de reutilizar conclusões. O gate R021 recebe essa epoch como entrada; não implementa aquisição do estado de uma aeronave.
4. **Autoridade é observada separadamente.** Uma amostra temporalmente qualificada não concede controle. A autorização de missão, o proprietário atual do controle e a sustentação das observações precisam ter contratos distintos.
5. **Perda de autoridade exige um recibo próprio.** Solicitar uma mudança, receber callback e observar o comportamento são eventos diferentes. Um estado “running” ou um envio recente não substitui observação do efeito.
6. **Falha de observação não equivale a confirmação de parada.** A regra local de suspender uma conclusão não deve ser descrita como comportamento físico garantido do equipamento.

O ensaio R021 usa servidor abstrato com pausa de serviço. Não reproduz a taxa da interface DJI e não representa arbitragem CAN, controle embarcado ou voo. A ligação técnica está na necessidade de conservar idade, modo, origem e autoridade como propriedades verificáveis.

## Fontes e escopo

- **D1.** [IVirtualStickManager — Android, MSDK v5.21.0](https://developer.dji.com/api-reference-v5/android-api/Components/IVirtualStickManager/IVirtualStickManager.html). Consulta dirigida aos blocos de habilitação e modo/envio, além de listeners e enums; sem afirmação de leitura integral de todo o SDK.
- **D2.** [DJIFlightController — iOS legado](https://developer.dji.com/api-reference/ios-api/Components/FlightController/DJIFlightController.html). Leitura dirigida de Virtual Sticks, reconexão e envio. As condições permanecem ligadas a essa interface.
- **D3.** [Virtual Stick Sample — tutorial de 2024](https://developer.dji.com/doc/mobile-sdk-tutorial/en/tutorials/virtual-stick.html). Busca indexada recuperada; abertura sem linhas legíveis nesta rodada.

