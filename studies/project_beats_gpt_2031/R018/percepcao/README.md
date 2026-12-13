# Contrato de percepção R018

Extensão isolada do ensaio de observabilidade R017. Código Python padrão, sem dependências externas ou IO de atuadores. Execute `python3 replay_cenarios.py` neste diretório. A execução sobrescreve apenas RESULTADOS_REPLAY.json, com todas as entradas e saídas sintéticas.

O contrato verifica a coerência de declarações, sem autenticar o sensor ou provar seus limites físicos. Componentes, épocas e montagens precisam ser associados por um adaptador confiável; o campo component_id evita troca textual acidental, não oferece identidade criptográfica. O mapa de relógio deve já estar qualificado. acquired_ns e uncertainty_ns devem limitar o instante real no relógio de decisão; recebido_ns não substitui aquisição.

`held_last_value=false` requer evidência da semântica do fornecedor/adaptador. Se a API DJI não permite saber se a grandeza atualiza, não se inventa o campo: ela permanece inconclusiva até haver observação independente suficiente. Valores iguais adquiridos de novo podem ser saudáveis; a regra de sequência não diagnostica congelamento pelo valor.

O agregado usa soma de peso unitário como R017; não implementa filtro de Kalman nem fusão ponderada. O vetor alvo, referencial, unidades e coeficientes pertencem ao mesmo problema físico. Ausência de sobreposição declarada entre domínios não é independência demonstrada.

No orçamento, energia restante é limite inferior de energia entregável. wake_energy_J mais transfer_energy_J inclui todas as cargas concomitantes e perdas na transição sem dupla contagem. Energia de espera já consumida está refletida na reserva remanescente. A duração do serviço posterior é contada depois da transição. Preservação do apoio deve ser demonstrada em todas as fases: estar parado não prova apoio passivo.

O arquivo de revisão independente conserva defeitos intermediários encontrados, correções e hashes finais. 46 cenários executados pelo coordenador; seis probes próprios executados pelo revisor. Nenhum resultado é certificado como prazo, consumo ou desempenho físico.
