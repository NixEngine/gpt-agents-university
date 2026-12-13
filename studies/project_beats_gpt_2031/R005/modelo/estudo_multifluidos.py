#!/usr/bin/env python3
"""W007--W009: deterministic conceptual heat transport and thermal network.

Uses standard library only. Values and limitations are in configuracao.json.
No CFD, pump curve, phase change, battery chemistry or hardware validation.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ("imersao", "transporte", "bateria", "dreno")


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def epsilon_counterflow(ua, c_source, c_sink):
    if min(ua, c_source, c_sink) <= 0:
        return 0.0
    cmin, cmax = min(c_source, c_sink), max(c_source, c_sink)
    ntu, ratio = ua / cmin, cmin / cmax
    if abs(ratio - 1.0) < 1e-12:
        return ntu / (1.0 + ntu)
    a = math.exp(-ntu * (1.0 - ratio))
    return (1.0 - a) / (1.0 - ratio * a)


def hydraulic_rows(config):
    out = []
    h = config["hidraulica"]
    for fluid in config["propriedades_publicadas"]:
        rho, cp, mu = fluid["rho_kg_m3"], fluid["cp_J_kgK"], fluid["mu_Pa_s"]
        flow = h["calor_transportado_W"] / (rho * cp * h["delta_T_K"])
        for diameter in h["diametros_m"]:
            velocity = flow / (math.pi * diameter**2 / 4)
            reynolds = rho * velocity * diameter / mu
            entrance = 0.05 * reynolds * diameter
            valid = reynolds < h["limiar_Re_laminar"]
            pressure = 128 * mu * h["comprimento_m"] * flow / (math.pi * diameter**4) if valid else None
            power = pressure * flow if pressure is not None else None
            out.append({
                "fluido": fluid["id"], "T_propriedade_C": fluid["T_C"],
                "rho_kg_m3": rho, "cp_J_kgK": cp, "mu_Pa_s": mu,
                "k_W_mK": fluid["k_W_mK"], "rho_cp_J_m3K": rho * cp,
                "Q_termico_W": h["calor_transportado_W"], "delta_T_K": h["delta_T_K"],
                "vazao_L_min": flow * 60000, "vazao_massica_kg_s": flow * rho,
                "diametro_mm": diameter * 1000, "comprimento_m": h["comprimento_m"],
                "velocidade_m_s": velocity, "Re": reynolds,
                "entrada_laminar_estimativa_m": entrance,
                "entrada_sobre_comprimento": entrance / h["comprimento_m"],
                "dominio_Re": "laminar" if valid else "fora_do_modelo",
                "delta_p_tubo_Pa": pressure, "potencia_hidraulica_W": power,
                "eficiencia_bomba_assumida": h["eficiencia_bomba"],
                "potencia_eletrica_estimada_W": power / h["eficiencia_bomba"] if power is not None else None,
                "nota": "propriedades_constantes_no_ponto; tubo_reto_desenvolvido; sem_entrada_conexoes_trocador",
                "fonte": fluid["fonte"], "pagina": fluid["pagina"]
            })
    return out


def exchanger_rows(config):
    x = config["trocador"]
    out = []
    for source_t in x["fontes_C"]:
        for ua in x["UA_W_K"]:
            eps = epsilon_counterflow(ua, x["C_fonte_W_K"], x["C_destino_W_K"])
            k = eps * min(x["C_fonte_W_K"], x["C_destino_W_K"])
            signed = k * (source_t - x["destino_C"])
            heating = max(0.0, signed)
            out.append({
                "T_fonte_entrada_C": source_t, "T_destino_entrada_C": x["destino_C"],
                "C_fonte_W_K": x["C_fonte_W_K"], "C_destino_W_K": x["C_destino_W_K"],
                "UA_W_K": ua, "epsilon": eps, "condutancia_efetiva_W_K": k,
                "Q_assinado_se_conectado_W": signed,
                "Q_aquecimento_permitido_W": heating,
                "T_fonte_saida_rota_aquecimento_C": source_t - heating / x["C_fonte_W_K"],
                "T_destino_saida_rota_aquecimento_C": x["destino_C"] + heating / x["C_destino_W_K"],
                "estado_rota_aquecimento": "aberta" if signed > 0 else "isolada_por_gradiente",
                "hipotese": "contracorrente_estacionario; propriedades_constantes; sem_perdas_externas",
            })
    return out


def clip(value, lower=0.0, upper=1.0):
    return max(lower, min(upper, value))


def forcing(scenario, time):
    return {
        "radiador_bloqueado": scenario.get("falha_radiador_s") is not None and time >= scenario["falha_radiador_s"],
        "pedido_dreno": scenario.get("pedido_dreno_intervalo_s") is not None and scenario["pedido_dreno_intervalo_s"][0] <= time < scenario["pedido_dreno_intervalo_s"][1],
    }


def powers(temps, config, scenario, external):
    n = {**config["rede_hipotetica"], **scenario.get("parametros_rede", {})}
    ti, tt, tb, td = temps
    amb = scenario["T_ambiente_C"]
    limitation = clip((n["limite_modulacao_fim_C"] - ti) / (n["limite_modulacao_fim_C"] - n["limite_modulacao_inicio_C"])) if scenario.get("limitador_local", False) else 1.0
    p_e = scenario["P_eletronica_W"] * limitation + scenario.get("P_eletronica_minima_W", 0) * (1 - limitation)
    p_m = scenario["P_perdas_motor_W"] * limitation
    heaters = [0.0, 0.0]
    if scenario.get("preaquecimento", False):
        heaters[0] = n["aquecedor_imersao_max_W"] * clip((n["aquecedor_imersao_alvo_C"] - ti) / n["faixa_proporcional_aquecedor_K"])
        heaters[1] = n["aquecedor_transporte_max_W"] * clip((n["aquecedor_transporte_alvo_C"] - tt) / n["faixa_proporcional_aquecedor_K"])
    pump_i, pump_t = scenario["bombas_dissipacao_W"]
    p_in = [p_e + pump_i + heaters[0], p_m + pump_t + heaters[1], scenario["P_autocalor_bateria_W"], 0.0]
    k_hx = epsilon_counterflow(n["UA_trocador_W_K"], n["C_fluxo_imersao_W_K"], n["C_fluxo_transporte_W_K"]) * min(n["C_fluxo_imersao_W_K"], n["C_fluxo_transporte_W_K"])
    q_it = k_hx * (ti - tt)
    q_tb = min(n["ramo_bateria_max_W"], n["G_bateria_max_W_K"] * clip((n["bateria_alvo_C"] - tb) / n["faixa_proporcional_bateria_K"]) * max(tt - tb, 0.0))
    q_td = min(n["ramo_dreno_max_W"], n["G_dreno_max_W_K"] * clip((n["dreno_alvo_C"] - td) / n["faixa_proporcional_dreno_K"]) * max(tt - td, 0.0)) if external["pedido_dreno"] else 0.0
    aperture = clip((tt - n["radiador_abertura_inicio_C"]) / (n["radiador_abertura_fim_C"] - n["radiador_abertura_inicio_C"]))
    g_rad = n["G_radiador_max_W_K"] * aperture if not external["radiador_bloqueado"] else 0.0
    q_rad = g_rad * (tt - amb)
    losses = [g * (t - amb) for g, t in zip(n["G_envoltoria_W_K"], temps)]
    net = [p_in[0] - q_it - losses[0], p_in[1] + q_it - q_tb - q_td - q_rad - losses[1], p_in[2] + q_tb - losses[2], p_in[3] + q_td - losses[3]]
    return {
        "P_entrada_total_W": sum(p_in), "P_eletronica_W": p_e, "P_perdas_motor_W": p_m,
        "P_aquecedor_imersao_W": heaters[0], "P_aquecedor_transporte_W": heaters[1],
        "P_bombas_W": pump_i + pump_t, "P_bateria_W": scenario["P_autocalor_bateria_W"],
        "Q_imersao_transporte_W": q_it, "Q_transporte_bateria_W": q_tb,
        "Q_transporte_dreno_W": q_td, "Q_radiador_W": q_rad,
        "Q_envoltoria_total_W": sum(losses), "G_radiador_W_K": g_rad,
        "fator_carga_local": limitation, "net": net,
    }


def rates(state, config, scenario, external):
    p = powers(state[:4], config, scenario, external)
    deriv = [q / c for q, c in zip(p["net"], config["rede_hipotetica"]["capacidades_J_K"])]
    # The same RK quadrature advances energy receipts. Internal transfer is counted
    # only in separate diagnostics and cancels from the global energy balance.
    return deriv + [p["P_entrada_total_W"], p["Q_envoltoria_total_W"] + p["Q_radiador_W"], p["P_aquecedor_imersao_W"] + p["P_aquecedor_transporte_W"], p["P_bombas_W"], p["Q_transporte_bateria_W"], p["Q_transporte_dreno_W"], p["P_eletronica_W"], p["P_perdas_motor_W"]]


def rk4_step(state, dt, derivative):
    k1 = derivative(state)
    k2 = derivative([y + dt * k / 2 for y, k in zip(state, k1)])
    k3 = derivative([y + dt * k / 2 for y, k in zip(state, k2)])
    k4 = derivative([y + dt * k for y, k in zip(state, k3)])
    return [y + dt * (a + 2 * b + 2 * c + d) / 6 for y, a, b, c, d in zip(state, k1, k2, k3, k4)]


def simulate(config, scenario, dt, keep=True):
    cap = config["rede_hipotetica"]["capacidades_J_K"]
    initial = scenario["T_inicial_C"]
    state = list(initial) + [0.0] * 8
    final_time = config["rede_hipotetica"]["duracao_s"]
    rows = []
    max_residual = 0.0
    first_crossing = None
    minimum = initial[:]
    maximum = initial[:]
    time = 0.0
    while True:
        p = powers(state[:4], config, scenario, forcing(scenario, time))
        stored = sum(c * (t - t0) for c, t, t0 in zip(cap, state, initial))
        residual = stored - (state[4] - state[5])
        max_residual = max(max_residual, abs(residual))
        if state[0] >= config["rede_hipotetica"]["limiar_diagnostico_imersao_C"] and first_crossing is None:
            first_crossing = time
        minimum = [min(a, b) for a, b in zip(minimum, state)]
        maximum = [max(a, b) for a, b in zip(maximum, state)]
        if keep:
            row = {"cenario": scenario["id"], "tempo_s": time, "dt_s": dt}
            row.update({f"T_{name}_C": value for name, value in zip(NAMES, state)})
            row.update({key: value for key, value in p.items() if key != "net"})
            row.update({"E_entrada_J": state[4], "E_saida_ambiente_J": state[5], "E_armazenada_variacao_J": stored,
                        "residuo_energia_J": residual, "E_aquecedores_J": state[6], "E_bombas_J": state[7],
                        "E_entregue_bateria_J": state[8], "E_entregue_dreno_J": state[9],
                        "E_eletronica_J": state[10], "E_perdas_motor_J": state[11]})
            rows.append(row)
        if time >= final_time:
            break
        step = min(dt, final_time - time)
        # All exogenous event times are multiples of both supported dt values.
        # Midpoint sampling avoids adding a fraction of a new regime to the old step.
        external = forcing(scenario, time + step / 2)
        state = rk4_step(state, step, lambda y: rates(y, config, scenario, external))
        time += step
        if not all(math.isfinite(v) for v in state):
            raise ArithmeticError("nonfinite state")
    summary = {"cenario": scenario["id"], "dt_s": dt, "duracao_s": final_time,
               **{f"T_{name}_final_C": v for name, v in zip(NAMES, state)},
               **{f"T_{name}_min_C": v for name, v in zip(NAMES, minimum)},
               **{f"T_{name}_max_C": v for name, v in zip(NAMES, maximum)},
               "E_entrada_Wh": state[4] / 3600, "E_saida_ambiente_Wh": state[5] / 3600,
               "E_aquecedores_Wh": state[6] / 3600, "E_bombas_Wh": state[7] / 3600,
               "E_entregue_bateria_Wh": state[8] / 3600, "E_entregue_dreno_Wh": state[9] / 3600,
               "E_eletronica_solicitada_Wh": scenario["P_eletronica_W"] * final_time / 3600,
               "E_eletronica_efetiva_Wh": state[10] / 3600,
               "E_perdas_motor_solicitada_Wh": scenario["P_perdas_motor_W"] * final_time / 3600,
               "E_perdas_motor_efetiva_Wh": state[11] / 3600,
               "E_carga_termica_reduzida_Wh": ((scenario["P_eletronica_W"] + scenario["P_perdas_motor_W"]) * final_time - state[10] - state[11]) / 3600,
               "residuo_energia_max_abs_J": max_residual,
               "primeiro_cruzamento_diagnostico_60C_s": first_crossing}
    return rows, summary, state


def verify(config, runs):
    # Independent closed-form solution: two insulated, well mixed bodies exchange
    # heat only with each other. Total energy is constant and difference decays.
    c1, c2, g, t1, t2 = 1000.0, 2000.0, 5.0, 50.0, 0.0
    equilibrium = (c1 * t1 + c2 * t2) / (c1 + c2)
    errors = []
    for step in (20.0, 10.0, 5.0):
        y = [t1, t2]
        for _ in range(int(1000 / step)):
            y = rk4_step(y, step, lambda z: [-g * (z[0] - z[1]) / c1, g * (z[0] - z[1]) / c2])
        delta = (t1 - t2) * math.exp(-g * (1 / c1 + 1 / c2) * 1000)
        exact = [equilibrium + c2 / (c1 + c2) * delta, equilibrium - c1 / (c1 + c2) * delta]
        errors.append({"dt_s": step, "erro_max_C": max(abs(a - b) for a, b in zip(y, exact)), "energia_residuo_J": c1 * (y[0] - t1) + c2 * (y[1] - t2)})
    convergence = []
    for scenario in config["cenarios_transientes"]:
        coarse_rows, coarse_summary, coarse = runs[(scenario["id"], 10)]
        fine_rows, fine_summary, fine = runs[(scenario["id"], 5)]
        trajectory = max(abs(coarse_rows[i][f"T_{name}_C"] - fine_rows[2 * i][f"T_{name}_C"]) for i in range(len(coarse_rows)) for name in NAMES)
        convergence.append({"cenario": scenario["id"], "diferenca_max_temperatura_trajetoria_10s_5s_C": trajectory,
                            "diferenca_final_max_C": max(abs(a - b) for a, b in zip(coarse[:4], fine[:4])),
                            "diferenca_energia_entrada_J": abs(coarse[4] - fine[4])})
    maximum_balance = max(x[1]["residuo_energia_max_abs_J"] for x in runs.values())
    no_source = {"id": "controle_equilibrio", "T_ambiente_C": -40.0, "T_inicial_C": [-40.0] * 4,
                 "P_eletronica_W": 0.0, "P_perdas_motor_W": 0.0, "P_autocalor_bateria_W": 0.0, "bombas_dissipacao_W": [0.0, 0.0]}
    _, _, equilibrium_state = simulate(config, no_source, 10, keep=False)
    equilibrium_error = max(abs(t + 40.0) for t in equilibrium_state[:4])
    reverse_gradient_rows = [r for r in exchanger_rows(config) if r["T_fonte_entrada_C"] == 8]
    reverse_gradient_max = max(r["Q_aquecimento_permitido_W"] for r in reverse_gradient_rows)
    assert reverse_gradient_max == 0.0
    result = {"escopo": "verificacao_numerica_da_formulacao; nao_validacao_fisica",
              "analitico_dois_corpos": errors, "refinamento_rede": convergence,
              "maior_residuo_energia_J": maximum_balance,
              "equilibrio_sem_fonte_erro_C": equilibrium_error,
              "controle_gradiente": {"fonte_C": 8, "bateria_C": 10, "casos_UA": len(reverse_gradient_rows), "transferencia_passiva_aquecimento_max_W": reverse_gradient_max}}
    assert maximum_balance < 1e-6
    assert equilibrium_error == 0
    assert errors[-1]["erro_max_C"] < errors[0]["erro_max_C"]
    assert all(x["diferenca_max_temperatura_trajetoria_10s_5s_C"] < 0.01 for x in convergence)
    return result


def main():
    config = json.loads((HERE / "configuracao.json").read_text(encoding="utf-8"))
    hydraulic = hydraulic_rows(config)
    exchangers = exchanger_rows(config)
    write_csv(HERE / "W007_hidraulica_completa.csv", hydraulic)
    write_csv(HERE / "W008_trocador_completo.csv", exchangers)
    runs, summaries = {}, []
    for scenario in config["cenarios_transientes"]:
        for dt in config["rede_hipotetica"]["passos_s"]:
            run = simulate(config, scenario, dt)
            runs[(scenario["id"], dt)] = run
            write_csv(HERE / f'W009_{scenario["id"]}_dt{dt}s.csv', run[0])
            summaries.append(run[1])
    write_csv(HERE / "W009_resumo_todos.csv", summaries)
    checks = verify(config, runs)
    (HERE / "verificacao_numerica.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"W007_casos": len(hydraulic), "W008_casos": len(exchangers),
                      "W009_cenarios": len(config["cenarios_transientes"]), "W009_passos_por_cenario": config["rede_hipotetica"]["passos_s"],
                      "W009_linhas_brutas": sum(len(r[0]) for r in runs.values()),
                      "residuo_energia_max_J": checks["maior_residuo_energia_J"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
