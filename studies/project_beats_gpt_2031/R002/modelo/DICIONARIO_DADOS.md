# W001 — Dicionário dos dados

`varredura_completa.csv`, `resumo_referencia.csv` e `movimento_relativo.csv` usam as mesmas colunas. Cada linha representa um estado independente; não existe integração temporal. O resumo contém 24 linhas identificadas do conjunto completo. Os casos de movimento constituem um apêndice separado de 160 linhas.

## Identidade e geometria

| Coluna | Unidade | Definição |
|---|---|---|
| layout | texto | Identificador de arranjo ou módulo isolado |
| counts | texto | Quantidades de cada módulo |
| module_count | 1 | Número total de módulos |
| rotor_area_m2 | m² | Soma das áreas circulares varridas |
| sum_external_discs_m2 | m² | Soma das áreas dos discos externos de acomodação |
| sum_frontal_annuli_m2 | m² | Área externa menos área de rotor |
| module_aux_budget_W | W | Soma dos orçamentos auxiliares individuais |
| electrical_cap_W | W | Soma dos tetos elétricos hipotéticos de projeto |

## Cenário e escoamento

| Coluna | Unidade | Definição |
|---|---|---|
| performance_scenario | texto | baixo/base/alto, sem probabilidade associada |
| Cp_assumed | 1 | Coeficiente de potência mecânica assumido |
| efficiency_assumed | 1 | Rendimento eletromecânico assumido |
| density_kg_m3 | kg/m³ | Densidade de cenário |
| wind_speed_m_s | m/s | Módulo do vento no referencial do solo |
| wind_yaw_deg | grau | Direção desse vento em relação a +x |
| wind_vx_m_s, wind_vy_m_s | m/s | Componentes do vento |
| body_vx_m_s, body_vy_m_s | m/s | Componentes do deslocamento corporal |
| relative_vx_m_s, relative_vy_m_s | m/s | Vento menos velocidade corporal |
| relative_speed_m_s | m/s | Módulo da velocidade relativa, usado nos limiares de entrada/corte |
| k_local_velocity_assumed | 1 | Fator global de exposição/velocidade local |
| normal_incident_velocity_m_s | m/s | Parte positiva da componente relativa em +x |
| local_normal_velocity_m_s | m/s | Componente normal multiplicada por k |
| control_state | texto | abaixo_entrada, corte_superior, sem_fluxo_normal, geracao ou geracao_limitada |

## Potência e contabilidade

| Coluna | Unidade | Definição |
|---|---|---|
| wind_flux_normal_W | W | 0,5 rho A vn³ |
| mechanical_potential_W | W | Fluxo de referência multiplicado por Cp |
| electrical_potential_W | W | Potencial mecânico multiplicado por rendimento |
| mechanical_extracted_controlled_W | W | Extração correspondente à entrega limitada e ao rendimento; pressupõe controle de captação |
| mechanical_potential_not_extracted_W | W | Potencial mecânico que o modelo pressupõe não extraído devido ao controle |
| conversion_losses_W | W | Extração mecânica controlada menos potência bruta no barramento |
| wind_flux_not_extracted_W | W | Fluxo normal de referência menos extração mecânica controlada |
| electrical_gross_bus_W | W | Entrega elétrica antes dos consumidores auxiliares |
| supervisor_budget_W | W | Reserva do supervisor por arranjo |
| total_aux_budget_W | W | Reserva do supervisor mais auxiliares dos módulos |
| electrical_net_bus_W | W | Entrega bruta menos reservas; mantém valores negativos |
| positive_available_bus_W | W | Parte positiva da potência líquida |
| aux_supply_deficit_W | W | Magnitude da parcela líquida negativa |
| energy_balance_residual_W | W | Fluxo normal menos parcela não extraída, perdas de conversão e entrega bruta |

## Referências de carga e cinemática

| Coluna | Unidade | Definição |
|---|---|---|
| rotor_normal_force_reference_N | N | 0,5 rho vn² Arotor Ct, com Ct=0,70 hipotético |
| annulus_normal_force_reference_N | N | 0,5 rho vn² Aanel Cd, com Cd=1,0 hipotético |
| frontal_normal_force_reference_N | N | Soma das duas referências anteriores |
| closed_face_aligned_force_reference_N | N | Referência de faces externas obturadas e alinhadas, Cd=1,2 e velocidade relativa completa |
| aero_work_on_body_reference_W | W | Força normal de referência vezes velocidade corporal em x |
| opposing_mechanical_load_reference_W | W | Magnitude da parte negativa do trabalho anterior |
| net_less_opposing_mechanical_work_reference_W | W | Potência líquida menos trabalho mecânico oposto; diagnóstico, não eficiência de missão |
| reference_kinematic_rpm_min, reference_kinematic_rpm_max | rpm | Extremos entre tamanhos do arranjo para lambda=3; não prevê rotação real ou ótima |
| Re_D_reference_min, Re_D_reference_max | 1 | Extremos do Reynolds baseado em diâmetro, usando viscosidade de referência |

As forças excluem torso, laterais de dutos, distribuição real dos apoios e efeitos transitórios. Os coeficientes de carga não são resolvidos conforme o estado do controle. Mesmo fora da faixa de geração, os campos cinemáticos e de força permanecem referências paramétricas, não estados físicos simulados.

`modulos_dimensionais.csv/json` registra envelopes, área, teto hipotético, exemplo de rotação/Reynolds e massa desconhecida. `cargas_referencia_30m_s.csv` contém as referências de face obturada a 30 m/s e o momento ilustrativo para braço de 1 m. `verificacoes.json` documenta o alcance da conferência numérica.
