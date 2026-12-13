# DJI Air 3S — percepção e condições de utilização

13 de dezembro de 2026. Continuação documental da bancada GPT.2031.

## Fontes e cobertura

Fontes primárias: [especificações](https://www.dji.com/air-3s/specs), [FAQ](https://www.dji.com/air-3s/faq), [downloads](https://www.dji.com/air-3s/downloads) e [manual inglês](https://dl.djicdn.com/downloads/DJI_Air_3S/UM/20260423/DJI_Air_3S_um_en.pdf).

O manual recebido tem 94 páginas, 5.794.821 bytes e SHA-256 9b85587eff087d2c62bdcb15e8dd3fdf5c81747073cbd07d4345dde82f67a619. A listagem de downloads indica 23/04/2026; o documento mantém copyright 2024. Essas datas têm funções distintas.

Foram lidas as extrações completas de 14 páginas PDF: 28, 29, 30, 39, 41, 42, 44, 45, 46, 49, 50, 51, 54 e 55. Foram inspecionadas visualmente as páginas 28, 45 e 46. Gerar outras imagens não conta como inspeção. Não houve leitura integral das 94 páginas nem teste de aeronave.

## Especificações e FAQ

O fabricante combina visão binocular omnidirecional, LiDAR frontal e infravermelho inferior. O LiDAR declara alcance noturno de 0,5–25 m para refletividade acima de 10%, com campo de 60° × 60°. O infravermelho inferior declara 0,3–8 m sob a condição de refletividade indicada. A bateria é Li-ion 4S, 4.276 mAh, 14,6 V e 62,5 Wh. A resistência máxima ao vento declarada é 12 m/s.

A FAQ diferencia iluminação superior a 1 lux para percepção noturna de obstáculos e superior a 10 lux para memorização de percurso sem sinal de satélites, com textura suficiente. Assim, o rótulo geral de uma capacidade não substitui as condições específicas de cada função.

## Recorte do manual

A decolagem sem GNSS exige vento inferior a 3 m/s, altura entre 2 e 30 m e desvio de obstáculos habilitado. Nesse retorno, obstáculos dinâmicos não são reconhecidos. Sport desativa desvio; ATTI pode perder frenagem e manutenção de posição. ActiveTrack acompanha categorias e pode trocar inadvertidamente de objeto; oclusão pode anteceder busca e pairado. Restaurar o enlace não encerra automaticamente o retorno. A carga admite 5–40 °C. Há tensão documental entre a frase sobre indisponibilidade visual à noite na página 51 e a FAQ noturna; o contexto operacional precisa ser conciliado.

## Inferência própria para GPT.2031

Cada capacidade deve carregar modalidade, condição ambiental, configuração, validade temporal e comportamento de degradação. Uma detecção visual, uma distância LiDAR, a identidade do alvo e a autoridade para mover o sistema são campos diferentes. Esta é uma proposta de contrato, não uma descrição do software interno da DJI.

A diversidade dos canais pode tornar certas diferenças observáveis, mas a contribuição concreta depende do ambiente: textura, refletividade, luz, movimento e cobertura espacial. Esses campos precisam acompanhar o dado recebido para que a composição entre observadores preserve seu significado.

O reconhecimento de uma categoria humana não demonstra reconhecimento biométrico de identidade. Nas páginas consultadas não foram identificados o modelo da IMU, sua taxa de amostragem, a identificação completa do processador, os ganhos do controlador ou a arquitetura interna do estimador. A ausência desses detalhes no recorte não é prova de ausência na aeronave ou em todo o acervo.

Próximos procedimentos: conferir a relação entre manual, firmware e FAQ; completar um mapa por modalidade; relacionar o contrato de aquisição ao estimador temporal R024. Nenhuma dessas etapas foi marcada como executada.
