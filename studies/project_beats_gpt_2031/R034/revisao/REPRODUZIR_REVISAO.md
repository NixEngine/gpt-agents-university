# Reprodução da revisão R034

`python recontar_r034.py` lê integralmente a campanha já preservada e os derivados de recuperação v1 usados na primeira recontagem. Não executa filhos nem reenvia efeitos. A qualificação final v2 está em `REVISAO_CORRECAO_V2.json` e no parecer.

`probes_recuperacao.py` cria cinco fontes sintéticas e seis recuperações somente leitura, incluindo a repetição da inspeção do mesmo prefixo. O diretório `probes_recuperacao/` é criado exclusivamente: para repetir, use uma cópia separada do código/pasta da revisão, preservando os artefatos recebidos. O script não é uma nova campanha de processo.

Os resultados conservam os momentos da revisão: 18 verificações de recuperação, 16 grupos de recontagem e 10 verificações dirigidas da correção final v2. Não some essas contagens como observações independentes. As limitações da flag v1 e da versão intermediária não foram apagadas.

Os arquivos do produtor devem permanecer em `../adaptador`, incluindo o run único, fixtures e recuperações. A biblioteca e o código usados são identificados por hash nos relatórios. Nenhum comando desta revisão é necessário para publicar o resultado já congelado.
