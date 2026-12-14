#!/usr/bin/env python3
"""Contas próprias; entradas históricas PDF135 e140; sem ensaio físico ou estimativa de latência."""
from fractions import Fraction as F
from pathlib import Path
import json, math

def value(x):
    return {'fracao':str(x), 'decimal':float(x)}

total=F(1,2)*F(44,36)
bottle=total/576
tank=bottle*36
side=tank*8
series=side/2
period=2*math.pi*math.sqrt(float(F('0.15275')/10**6)*float(F(7,10**5)))
data={
 'escopo':'Recálculos próprios de Tesla R012; edição1978 PDF133–140; números aproximados da fonte não adquirem precisão experimental.',
 'dimensoes_PDF135':{'intervalo_tampoes_polegadas':'1/8','intervalo_mm':value(F(1,8)*F('25.4')),'diametro_tubo_polegadas':'1/4','diametro_mm':value(F(1,4)*F('25.4'))},
 'entradas_PDF140':{'padrao_mfd':0.5,'deflexao_padrao_graus':36,'deflexao_garrafas_graus':44,'garrafas':576,'garrafas_por_tanque':36,'tanques_por_lado':8,'lados':2,'fator_cm_por_mfd_usado_pela_fonte':900000,'leituras_individuais_tanques':None,'incerteza_medida':None},
 'sem_arredondamentos_intermediarios':{'total_mfd':value(total),'garrafa_mfd':value(bottle),'garrafa_cm':value(bottle*900000),'tanque_mfd':value(tank),'lado_mfd':value(side),'serie_mfd':value(series),'serie_cm':value(series*900000)},
 'contagem':{'tanques':value(F(576,36)),'compatibilidade_agrupamento':576==36*8*2},
 'caminhos_impressos':{
  'tanque_por_garrafa_arredondada':value(F('0.00106')*36),
  'lado_por_tanque_arredondado':value(F('0.03816')*8),
  'serie_por_lado_arredondado':value(F('0.30528')/2),
  'serie_por_total_arredondado':value(F('0.611')/4),
  'diferenca_entre_caminhos_serie_mfd':value(F('0.611')/4-F('0.30528')/2),
  'garrafa_cm_por_decimal_exibido':value(F('0.00106')*900000),'garrafa_cm_impresso':955,
  'igualdade_literal_garrafa_cm':F('0.00106')*900000==955,
  'tanque_cm_por_mfd_exibido':value(F('0.03816')*900000),'tanque_cm_por_955':36*955,
  'lado_cm_por_mfd_exibido':value(F('0.30528')*900000),'lado_cm_por_955':8*36*955,
  'serie_cm_por_mfd_final':value(F('0.15275')*900000),'serie_cm_impresso':137475,
  'igualdade_literal_serie_cm':F('0.15275')*900000==137475,
  'interpretacao':'Caminhos diferentes de arredondamento podem explicar as diferenças; não foi atribuída correção autoral nem incerteza experimental.'},
 'periodo_ideal':{'equacao':'T=2*pi*sqrt(L*C); f=1/T','L_H':7e-5,'C_F':0.15275e-6,
  'convencao':'mfd interpretado como microfarad para reproduzir expressão impressa com fator10^-3; não é nova calibração.',
  'T_recalculado_s':period,'T_recalculado_us':period*1e6,'f_recalculada_Hz':1/period,
  'T_impresso_s':2.054e-5,'f_impressa_Hz':48700,
  'diferenca_T_s':period-2.054e-5,'diferenca_f_Hz':1/period-48700,
  'f_recalculada_arredondada_centena':round((1/period)/100)*100,
  'freq_3_algarismos_compativel':round((1/period)/100)*100==48700,
  'e_medicao_fisica':False,'e_latencia':False},
 'nao_calculados':['Tempo de retirada da excitação','Tempo de detecção','Atraso entre contatos','Taxa de disparos sem sinal','Incerteza experimental das capacidades']
}
if __name__=='__main__':
    p=Path(__file__).with_name('RECALCULOS_R012.json')
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(p)
