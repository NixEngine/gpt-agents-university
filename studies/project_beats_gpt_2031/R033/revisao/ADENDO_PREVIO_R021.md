# Fronteira de renovação da informação — antes do contrato R033

Orientação adicional da coordenação recebida após os critérios iniciais e antes de ler contrato/código: conferir no **caminho do consumidor**, e não somente na documentação, que nova recepção/reprodução não renova a aquisição do conteúdo arquivado.

- `model_event_time`: pertence à origem numérica e ao passo do registro R031; não é traduzido para monotonic_ns.
- Criação atual do pacote, recepção no host e uso: eventos novos da aplicação, registrados separadamente do tempo do conteúdo.
- Referência admissível: `immutable_simulation_record` ou significado explícito equivalente, vinculado a hash e seletor.
- `physical_current_state`: desconhecido. Nenhum pacote recente transforma o arquivo antigo em medida física atual.

O probe de integração deve verificar que um pacote recém-criado com registro antigo conserva esses campos e a fronteira de autoridade ao ser admitido. Tempo k·dt não receberá calibração ou epoch de host inventados.
