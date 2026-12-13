# RAG Ethernet × Tesla × R021 — ponte dirigida R002A

**Resultado:** dois manuais originais do corpus fornecem mecanismos concretos para estudar ordem, validade temporal e recuperação. As três conexões abaixo são propostas de integração; não representam uma rede instalada ou comportamento físico demonstrado.

## Fontes diretamente lidas

| Fonte | Identificação e recorte efetivamente lido |
|---|---|
| **E1 — Manual-Comunicacao-Ethernet-TCPIP.pdf** | Drive [1_XlfwClr_Mr24yJFyrFzmGRjG-cuMoeM](https://drive.google.com/file/d/1_XlfwClr_Mr24yJFyrFzmGRjG-cuMoeM/view). Seção 1-2, fluxo/ordem TCP; estabelecimento da conexão; seção 4-1-1, timeout e keepalive. Linhas 70–104, 145–173 e 370–400 do texto extraído: **95 linhas**. |
| **E2 — 01-16 ERPS (G 8032) Configuration.pdf** | Drive [1JhlmQ59vIejdY4eP7om0F_gLKhMI0OMM](https://drive.google.com/file/d/1JhlmQ59vIejdY4eP7om0F_gLKhMI0OMM/view). Papéis das portas, VLANs de controle/dados, instância ERP, Guard/WTR/Holdoff/WTB e sequência de falha/recuperação. Linhas 120–218 e 380–440: **160 linhas**. |

Os dois IDs e hashes constam no [inventário do RAG](https://drive.google.com/file/d/19wtFDb1XUxdEe0XLyv9ve8khCkvdOtf9/view); metadados atuais retornaram os mesmos SHA-256. São **255 linhas de leitura dirigida da extração**, sem nova inspeção visual ou leitura integral dos PDFs de 33 e 59 páginas. O índice vetorial não foi executado. IDs, hashes, intervalos e limites estão em `ethernet_sources.json`.

## 1. Ordem de bytes, idade da observação e confirmação do efeito

**Evidência E1.** O manual descreve TCP como fluxo de bytes: três envios de 20 bytes podem ser recebidos como um fluxo de 60 bytes. Ordem e conteúdo preservados não definem, por si, fronteiras de comandos. O trecho de confirmação lido trata do estabelecimento de conexão. Timeout de recepção e keepalive pertencem às funções do equipamento descrito; seus valores não estabelecem o prazo de uma observação para controle.

**Conexão proposta.** O barco da US613809A avança o seletor por eventos recebidos. Uma implementação contemporânea precisa definir qual registro completo constitui um evento antes de avançar o estado; uma chamada de leitura da rede não deve ser confundida com um comando completo. A R021 acrescenta aquisição, chegada, conclusão e uso, e demonstrou no modelo abstrato que ordem preservada pode coexistir com idade vencida. A seção 10 de Local Relativity, conforme o adendo do root, também separa ordem causal de limite métrico.

O contrato deveria registrar **pedido, recebimento, admissão, aplicação e observação do efeito**, ligados à mesma identidade, época e configuração. ACK de transporte e confirmação física ocupam campos distintos. Essa separação é uma exigência proposta; os recortes lidos não demonstram ACK individual de atuação no barco nem auditam integralmente o protocolo TCP. Uma conexão confirmada tampouco identifica quem possui autorização para comandar um atuador.

**Ensaio proposto:** fragmentar e concatenar registros, repetir um comando e atrasar outro além do prazo. Conferir enquadramento, identidade, deduplicação, idade no uso e estado aplicado. Nenhum desses ensaios Ethernet foi executado nesta passada.

## 2. Enlace recuperado e sistema recuperado são estados diferentes

**Evidência E2.** O Guard limita a aceitação de mensagens de controle antigas durante recuperação; WTR aguarda antes da reversão para evitar alternância instável. O manual descreve atualização de FDB e mudanças de portas após falha e restabelecimento. Holdoff pode postergar a comunicação de uma falha à lógica ERPS.

**Conexão proposta.** No estudo do barco, restaurar o detector permite receber outro evento sem necessariamente restaurar fase do seletor, ângulo do leme ou trajetória. A seção 108.3 de Local Relativity distingue recuperar um snapshot de recompor a história. A R021 mostrou, por outro caminho, que uma amostra selecionada pode perder elegibilidade antes do uso, exigindo consulta ao estado corrente.

A recuperação deveria indicar **qual componente voltou**, quais estados foram observados e quais permissões precisam de revalidação. Guard/WTR oferecem uma referência de mecanismo; seus temporizadores não foram transportados para o prazo de 1,602 ms nem para o controle do barco.

**Ensaio proposto:** recuperar o enlace com comandos antigos ainda pendentes e com época/configuração alterada. Verificar que recuperação de comunicação não reaplica registros vencidos nem restaura automaticamente autorização revogada.

## 3. Dois caminhos podem conservar uma causa comum

**Evidência E2.** VLAN de controle transporta RAPS, enquanto VLANs de dados têm outra função. O manual exige mapeamento à instância ERP e alerta para tempestades e indisponibilidade quando a configuração necessária falta. A separação lógica tem requisitos próprios; ela não demonstra independência física entre os caminhos.

**Conexão proposta.** A seção 93.4 de Local Relativity ressalva que adicionar um canal não garante melhora estrita de identificação. O experimento sintético de coincidência R002 mostra como uma origem comum muda a probabilidade conjunta, sem estimar a probabilidade real de falha de switches. No barco, duas indicações também precisam ser relacionadas ao estado que se pretende reconstruir; as lâmpadas não equivalem a observação de todos os componentes internos.

Para a integração, proponho registrar dependências compartilhadas — nó, alimentação, conector, relógio e configuração — antes de contar caminhos como independentes. O RAG pode informar essa análise, mas o texto recuperado não autentica o emissor nem concede autoridade operacional.

**Ensaio proposto:** comparar perda de um caminho com perda de um recurso compartilhado e observar quais dados, confirmações e ações continuam disponíveis. Registrar explicitamente a hipótese de causa comum; o ensaio não foi realizado.

## Alcance preservado

O adendo [R008B](https://drive.google.com/file/d/1SHofw5dqSS65_LnhKondt-n5uYcFNFsf/view) foi consultado como contexto de contratos propostos; o simulador B777 não foi reexaminado. As conexões com o barco e Local Relativity usam os cadernos já produzidos pela equipe, sem somar nova leitura de seus originais. A triagem de um terceiro guia T1L não foi usada como evidência das três conexões.

Permanecem abertos os demais trechos dos manuais, demais fontes do RAG, validação do adaptador, relógios físicos, tratamento completo de ACKs e ensaios de falha/recuperação. Nenhum comando de manual foi executado, nenhum equipamento configurado e nenhum arquivo do R002 publicado foi alterado.

