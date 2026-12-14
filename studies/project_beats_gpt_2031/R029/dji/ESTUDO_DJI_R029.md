# DJI R029 — receber uma imagem, perceber um obstáculo e agir

Data local: 13/12/2026, America/Sao_Paulo. Continuação da R024. Consulta documental; nenhum voo, ensaio de hardware ou leitura integral nova do manual.

## Condições e funções declaradas

O FAQ do Air 3S condiciona a detecção visual noturna a superfícies discerníveis e iluminação superior a 1 lux; a memorização visual de caminhos sem GNSS tem requisito superior a 10 lux. Abaixo de 1 lux, o fabricante descreve o LiDAR frontal como capaz de manter detecção na direção frontal. Isso não estabelece percepção omnidirecional por LiDAR. [1]

As especificações declaram alcance noturno frontal de 0,5–25 m para o LiDAR sob refletividade superior a 10%. Também apresentam aproximadamente 120 ms como menor latência da transmissão entre aeronave e controle, com dependência das condições. Um mínimo informado não fornece um limite superior garantido nem o período do controlador de voo. [2]

O suporte distingue a janela Vision Assist do campo de detecção: menciona 70° exibidos e 90° para o sistema visual. Informa 566×424 pixels e 10 quadros/s para essa visualização. A janela pode continuar ativa com a ação de desvio de obstáculos desligada. O artigo lista Air 3S V01.00.0300 entre as versões compatíveis; não verificamos a versão instalada em qualquer aparelho nem afirmamos que seja a mais recente. [3]

## Uma divergência ainda aberta

Relemos a página 51 do manual já preservado na R024, edição identificada pelo URL de 23/04/2026. Seu texto apresenta indisponibilidade da visão à noite de modo geral. O FAQ atual qualifica o funcionamento pela luminosidade e distingue o LiDAR frontal. A condição luminosa esclarece a operação descrita, mas não constitui uma errata formal daquela frase do manual. Ficam preservados ambos os enunciados e suas fontes; não foi descoberta a causa editorial ou de versão da diferença. [1,4]

## Aplicação proposta à GPT.2031

As conclusões seguintes são inferências de projeto desta bancada:

- Uma imagem disponível não comprova que a função de proteção correspondente esteja habilitada.
- Um objeto ausente da janela exibida pode estar fora daquele recorte e ainda dentro do campo de outro sensor.
- Dez quadros/s da interface não determinam a frequência interna da IMU, da fusão ou do controle.
- Uma resposta ausente precisa de estado próprio. Convertê-la em «nenhum obstáculo» confunde falta de entrega com resultado negativo.
- Um prazo operacional exige informação sobre atrasos e sua variabilidade. A menor latência comercial não basta para calcular a probabilidade de entrega até o prazo.

O modelo R029 explora a última distinção com probabilidades hipotéticas explicitadas. Ele não estima essas probabilidades para um drone DJI. Para futura integração, propomos registrar aquisição, recebimento, representação exibida, direção/campo de visão, condições de operação, função habilitada, validade, natureza do limite de latência e versão da fonte. Os registros devem permitir conservar simultaneamente uma leitura válida, uma visualização parcial e uma função desabilitada.

## Cobertura e fontes

Leitura dirigida de três páginas web e releitura de uma página do PDF. Os dados públicos não revelam todos os componentes, algoritmos ou ciclos internos do fabricante. Não houve nova auditoria integral de RAP1 nesta passada.

1. [DJI Air 3S FAQ](https://www.dji.com/air-3s/faq), seções sobre visão noturna, LiDAR e retorno sem satélites.
2. [DJI Air 3S Specs](https://www.dji.com/air-3s/specs), seções Sensing e Video Transmission. A consulta redirecionou para a versão alemã.
3. [DJI Support — AR Return-to-Home, Vision Assist, Vision Positioning and Obstacle Avoidance](https://support.dji.com/help/content?customId=en-us03400008741&documentType=artical&lang=en&paperDocType=paper&re=AU&spaceId=34), seções Vision Assist e perguntas frequentes.
4. [DJI Air 3S User Manual, 23/04/2026](https://dl.djicdn.com/downloads/DJI_Air_3S/UM/20260423/DJI_Air_3S_um_en.pdf), PDF51; cópia R024 SHA-256 `9b85587eff087d2c62bdcb15e8dd3fdf5c81747073cbd07d4345dde82f67a619`.
