# Precisão de gramática antes do confronto final

A primeira implementação preservada em historico/validator_v1_legacy.py ainda listava quatro eventos legados R033 sem transições próprias no perfil R034: request_written, termination_requested, cancelled e producer_error. A revisão identificou que request_written podia contornar o registro de write_intent.

A versão corrente recusa esses quatro kinds como unsupported_kind. Isso não declara o protocolo R033 intrinsecamente inválido; significa que sua semântica não integra esta gramática R035/R034. A alteração é finita, preserva os84 eventos positivos R034 e evita alegar uma validação que não foi implementada. A contraprova independente e seu julgamento anterior ficam na revisão. Não há nova execução de processos.
