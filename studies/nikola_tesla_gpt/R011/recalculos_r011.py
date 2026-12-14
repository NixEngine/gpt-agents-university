#!/usr/bin/env python3
"""Recálculos limitados às páginas PDF125–132; não simulam a montagem histórica."""
from fractions import Fraction
from math import pi, sqrt
from pathlib import Path
import json


def f(x):
    return {"exato": str(x), "decimal": float(x)}


def series(c1, c2, voltage):
    c1, c2, voltage = map(Fraction, (c1, c2, voltage))
    cs = c1*c2/(c1+c2)
    p1, p2 = voltage*c2/(c1+c2), voltage*c1/(c1+c2)
    e = (c1*p1*p1+c2*p2*p2)/2
    return {"exemplo_matematico_nao_medicao": True,
            "C1": f(c1), "C2": f(c2), "P": f(voltage),
            "Cs": f(cs), "p1": f(p1), "p2": f(p2), "energia": f(e),
            "soma_tensoes_confere": p1+p2 == voltage,
            "igualdade_cargas_confere": c1*p1 == c2*p2,
            "energia_confere": e == cs*voltage*voltage/2}


data = {
    "fonte": "Colorado Springs Notes, edição 1978; PDF125–132 / impressas130–137",
    "unidades": "Conversões de comprimento usam 1 polegada = 2,54 cm; exemplos capacitivos são normalizados.",
    "duracao_aparencia_dourada": {
        "pagina_pdf": 125, "minutos": [5, 10], "segundos": [5*60, 10*60],
        "bordas_maximo_minutos_relatado": 30, "bordas_segundos": 30*60,
        "nao_e": "latência medida, distribuição amostral ou tempo físico do mecanismo"},
    "espiras_secundario": {
        "pagina_pdf": 129, "camadas_impressas": 32, "espiras_por_camada_impressas": 180,
        "total_impresso": 5670, "produto": 32*180, "diferenca_produto_menos_impresso": 32*180-5670,
        "igualdade_confere": 32*180 == 5670,
        "status": "Divergência preservada; não se escolheu qual número corrigir."},
    "perimetro_medio_secundario": {
        "pagina_pdf": 129, "fatores_extremos": [1.25, 3.5],
        "media_aritmetica_extremos": (1.25+3.5)/2, "fator_medio_impresso": 2.125,
        "igualdade_media_simples_confere": (1.25+3.5)/2 == 2.125,
        "perimetro_do_fator_impresso_polegadas": 2.125*pi,
        "perimetro_do_fator_impresso_cm": 2.125*pi*2.54,
        "perimetro_impresso_polegadas": 6.675, "perimetro_impresso_cm_aproximado": 17,
        "limite": "Sequência real e ponderação das espiras não discriminadas; média simples é hipótese de comparação."},
    "primario": {
        "pagina_pdf": 129, "espiras": 50, "media_polegadas": 10.6,
        "total_polegadas": f(Fraction(50)*Fraction('10.6')),
        "total_cm": f(Fraction(50)*Fraction('10.6')*Fraction('2.54')),
        "media_cm_convertida": f(Fraction('10.6')*Fraction('2.54')),
        "media_cm_impressa": 26.93,
        "diferenca_cm_impressa_menos_convertida": f(Fraction('26.93')-Fraction('10.6')*Fraction('2.54')),
        "comprimento_disponivel_polegadas": f(Fraction(4)-Fraction(1,4))},
    "garrafas": {
        "pagina_pdf": 129, "potencial_aproximado_V": 356, "deflexoes_medias_graus": [13, 9.5],
        "numero_leituras_reportado": 4, "leituras_individuais": None,
        "razao_capacidades": f(Fraction(130,95)), "razao_pesos": f(Fraction(23,36)),
        "limite": "Geometria e áreas não iguais; nenhuma constante dielétrica ou incerteza foi estimada."},
    "serie_ideal": [series(1,1,1), series(1,2,1), series(2,1,1)],
    "redistribuicao": {
        "pagina_pdf": 130,
        "equacao": "C1*P**2 = C1*p1**2 + C2*p2**2",
        "incognitas": ["p1", "p2"], "latencia_calculada": False,
        "limite_condicional": "|p2| <= |P|*sqrt(C1/C2), se isolado sem energia adicional e demais energias não negativas",
        "igualdade_condicional": "p1=0 e nenhuma energia retida em outro elemento ou dissipada",
        "exemplo_normalizado_C1_1_C2_2_P_1_p1_0": {"p2": sqrt(.5), "estado_atingido_demonstrado": False},
        "limite_interpretacao": "Não é dinâmica completa; indutância, perdas, chaveamento, fonte e instante precisam ser especificados."}
}

if __name__ == '__main__':
    dest = Path(__file__).with_name('RECALCULOS_R011.json')
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    print(dest)
