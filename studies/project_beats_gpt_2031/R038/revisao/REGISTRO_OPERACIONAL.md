# Registro operacional R038 — revisão

Leitura histórica, critérios, expectativas concretas e oráculo de bytes foram registrados antes de ler o novo código/resultados nos pontos descritos em `REVISAO_R038.md`. As expectativas concretas incorporaram o contrato recebido, incluindo a prioridade de erro e a ampliação declarada do payload. Essa adaptação ocorreu antes da execução dos documentos próprios.

O construtor, a execução dos 20 CLIs e a recontagem de captura terminaram com código de saída zero, stderr vazio e sem reexecução corretiva. A campanha real não foi repetida. Nenhum arquivo fonte do produtor ou arquivo bruto foi alterado pelo revisor.

O controle SQLite adicional foi motivado pela revisão estática de uma promessa de imutabilidade. Sua expectativa está no próprio programa, escrito antes da única execução em memória. Ele confirmou um limite do desenho e não é contado como falha do runner nem como reprodução da suíte SQLite do produtor. Código, resultados e rastros estão preservados.

Os erros de EAGAIN, EPIPE e journal deliberadamente injetado pertencem à captura do produtor e são parte dos dados avaliados. O revisor não os removeu nem os substituiu por uma execução bem-sucedida. Os resultados históricos de aceitação de permissão sem orçamento de chamadas também permanecem como evidência da diferença entre versões.

Nenhuma publicação externa foi realizada por esta frente. O manifesto de revisão enumera os arquivos locais; a persistência/publicação do pacote completo é responsabilidade da frente coordenadora.
