# Comunicado prévio — revisão R036

Critérios selados às 05:07:00 UTC em `CRITERIOS_PREVIOS.md`, SHA-256 `a90451d64ccf1541c11d8055563fc46cf0ddf6a88e7cb4b88ac6da2aff9c2c6e`.

Solicito caminho do contrato/plano antes da campanha e, depois, um único bruto integral. A revisão não repetirá a campanha por rotina. Verificará chamadas reais, retorno parcial `0<n<N`, EAGAIN/EPIPE efetivos e a reconciliação dos bytes pretendidos, aceitos e reportados como lidos. O caso R034 de 64 bytes deliberadamente pedidos, seguido de outra chamada, não será reutilizado como demonstração de partial write.

Um arquivo produzido pelo filho e recolhido posteriormente pode fornecer evidência retrospectiva de leitura; isso não deve reescrever o que o observador sabia antes de receber o ACK. Preservar separadamente leitura declarada, criação/transmissão de ACK, recebimento pelo observador e eventual arquivo recuperado após encerramento. ACK ausente não implica leitura zero. Saída do processo não implica pipe drenado.

O canal direto de colaboração com o produtor apresentou `agent thread limit reached` na primeira tentativa. A raiz recebeu os caminhos e o resumo dos critérios por mensagem; este arquivo mantém o comunicado acessível no diretório compartilhado.
