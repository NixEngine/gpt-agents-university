#!/usr/bin/env python3
"""E001: varredura estacionaria hipotetica. Usa apenas a biblioteca padrao.

As grandezas Q_* sao taxas de transferencia de calor em W, nao energia em J.
P_eletronica e assumida integralmente dissipada em calor na fronteira definida.
Este modelo nao calcula partida, autonomia, temperaturas transientes ou bombeamento.
"""

import argparse
import csv
import itertools
import json
import math
from pathlib import Path


def calcular(t_amb, t_alvo, ua, p_eletronica, fracao):
    """Resolve um balanco estacionario para t_amb <= t_alvo."""
    valores = (t_amb, t_alvo, ua, p_eletronica, fracao)
    if not all(math.isfinite(v) for v in valores):
        raise ValueError("Todos os parametros devem ser finitos.")
    if ua < 0 or p_eletronica < 0:
        raise ValueError("UA e potencia da eletronica devem ser nao negativas.")
    if not 0 <= fracao <= 1:
        raise ValueError("A fracao recuperavel deve estar entre 0 e 1.")
    if t_amb > t_alvo:
        raise ValueError("O dominio deste estudo exige T_amb <= T_alvo.")

    delta_t = t_alvo - t_amb
    perda = ua * delta_t
    potencial = fracao * p_eletronica
    recuperado = min(potencial, perda)
    aquecimento = max(0.0, perda - recuperado)
    poupado = perda - aquecimento
    return {
        "T_amb_C": t_amb,
        "T_alvo_C": t_alvo,
        "delta_T_K": delta_t,
        "UA_W_por_K": ua,
        "P_eletronica_W": p_eletronica,
        "f_recuperavel": fracao,
        "Q_perda_bateria_W": perda,
        "Q_potencial_recuperavel_W": potencial,
        "Q_recuperado_bateria_W": recuperado,
        "Q_aquec_sem_recuperacao_W": perda,
        "Q_aquec_com_recuperacao_W": aquecimento,
        "Q_aquec_evitado_W": poupado,
        "fracao_aquecimento_evitado": poupado / perda if perda else None,
        "Q_eletronica_fora_bateria_W": p_eletronica - recuperado,
        "residuo_balanco_bateria_W": recuperado + aquecimento - perda,
    }


def exigir(condicao, mensagem):
    if not condicao:
        raise AssertionError(mensagem)


def verificar(linhas):
    """Casos-limite e conservacao; nao constituem validacao de hardware."""
    casos = []

    sem_rec = calcular(-40, 20, 2, 200, 0)
    exigir(sem_rec["Q_recuperado_bateria_W"] == 0, "f=0 recuperou calor")
    exigir(sem_rec["Q_aquec_com_recuperacao_W"] == 120, "f=0 mudou demanda")
    casos.append("f=0: aquecimento adicional permanece em 120 W")

    fonte_nula = calcular(-40, 20, 2, 0, 1)
    exigir(fonte_nula["Q_aquec_evitado_W"] == 0, "Fonte nula produziu poupanca")
    casos.append("P_eletronica=0: nenhuma potencia termica recuperada")

    sem_gradiente = calcular(20, 20, 2, 200, 1)
    exigir(sem_gradiente["Q_recuperado_bateria_W"] == 0, "Demanda nula recebeu calor")
    exigir(sem_gradiente["Q_aquec_com_recuperacao_W"] == 0, "Demanda nula aquecida")
    exigir(sem_gradiente["fracao_aquecimento_evitado"] is None, "Fracao 0/0 definida")
    casos.append("T_amb=T_alvo: demanda e recuperacao nulas; fracao evitada indefinida")

    saturado = calcular(-40, 20, 2, 200, 1)
    exigir(saturado["Q_recuperado_bateria_W"] == 120, "Recuperacao excedeu demanda")
    exigir(saturado["Q_aquec_com_recuperacao_W"] == 0, "Saturacao incompleta")
    exigir(saturado["Q_eletronica_fora_bateria_W"] == 80, "Excedente perdido no balanco")
    casos.append("Saturacao: 120 W entregues a bateria, 80 W permanecem fora desse balanco")

    for f_invalida in (-0.1, 1.1):
        try:
            calcular(-40, 20, 2, 200, f_invalida)
        except ValueError:
            pass
        else:
            raise AssertionError("Fracao fora de [0,1] foi aceita")
    casos.append("Fracoes menores que 0 ou maiores que 1 sao rejeitadas")

    max_residuo = 0.0
    max_residuo_fonte = 0.0
    for r in linhas:
        perda = r["Q_perda_bateria_W"]
        rec = r["Q_recuperado_bateria_W"]
        aquec = r["Q_aquec_com_recuperacao_W"]
        fonte = r["P_eletronica_W"]
        exigir(0 <= rec <= min(perda, fonte), "Recuperacao fora dos limites")
        exigir(0 <= aquec <= perda, "Aquecimento fora dos limites")
        exigir(math.isclose(r["Q_aquec_evitado_W"], rec, abs_tol=1e-10), "Poupanca inconsistente")
        residuo = abs(rec + aquec - perda)
        residuo_fonte = abs(rec + r["Q_eletronica_fora_bateria_W"] - fonte)
        exigir(math.isclose(residuo, 0, abs_tol=1e-10), "Balanco da bateria nao fecha")
        exigir(math.isclose(residuo_fonte, 0, abs_tol=1e-10), "Contabilidade do calor da eletronica nao fecha")
        max_residuo = max(max_residuo, residuo)
        max_residuo_fonte = max(max_residuo_fonte, residuo_fonte)
    casos.append("Limites fisicos e balancos conferidos em todas as linhas da varredura")
    return {
        "status": "aprovado",
        "escopo": "verificacao numerica do modelo; nao validacao experimental ou de hardware",
        "casos_verificados": len(linhas),
        "tolerancia_absoluta_W": 1e-10,
        "maior_residuo_balanco_bateria_W": max_residuo,
        "maior_residuo_contabilidade_eletronica_W": max_residuo_fonte,
        "verificacoes": casos,
    }


def escrever_json(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    pasta_script = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parametros", type=Path, default=pasta_script / "parametros.json")
    parser.add_argument("--saida", type=Path, default=pasta_script)
    args = parser.parse_args()
    cfg = json.loads(args.parametros.read_text(encoding="utf-8"))
    combinacoes = itertools.product(
        cfg["temperaturas_ambiente_C"], cfg["UA_W_por_K"],
        cfg["potencias_eletronica_W"], cfg["fracoes_recuperacao"],
    )
    linhas = [calcular(t, cfg["temperatura_alvo_C"], ua, p, f) for t, ua, p, f in combinacoes]
    exigir(bool(linhas), "A varredura nao pode ser vazia")
    verificacoes = verificar(linhas)
    args.saida.mkdir(parents=True, exist_ok=True)
    with (args.saida / "varredura.csv").open("w", encoding="utf-8", newline="") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(linhas)
    escrever_json(args.saida / "verificacoes.json", verificacoes)
    escrever_json(args.saida / "caso_ilustrativo.json", {
        "rotulo": "Caso hipotetico ilustrativo; nao e especificacao de hardware",
        "resultado": calcular(-40, 20, 2, 200, 0.5),
    })
    print(json.dumps({"linhas_csv": len(linhas), "verificacao": verificacoes["status"],
                      "maior_residuo_W": verificacoes["maior_residuo_balanco_bateria_W"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
