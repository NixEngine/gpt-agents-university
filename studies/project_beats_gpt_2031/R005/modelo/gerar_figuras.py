from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

H=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def read(name):
 with (H/name).open() as f:return list(csv.DictReader(f))
def values(rows,key):return [float(r[key]) for r in rows]

fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
rows=read('W007_hidraulica_completa.csv')
for fluid,label,color in [('SYLTHERM_XLT','Silicone XLT','#1a7790'),('DOWFROST_50pct_PG_volume','PG 50% em volume','#c97822')]:
 r=sorted([x for x in rows if x['fluido']==fluid and x['diametro_mm']=='8.0'],key=lambda x:float(x['T_propriedade_C']))
 axes[0].plot(values(r,'T_propriedade_C'),values(r,'potencia_eletrica_estimada_W'),'o-',label=label,color=color)
 axes[1].plot(values(r,'T_propriedade_C'),[float(x['rho_cp_J_m3K'])/1e6 for x in r],'o-',label=label,color=color)
for a in axes:
 a.grid(alpha=.2);a.set_xlabel('Temperatura da propriedade [°C]');a.legend(frameon=False)
axes[0].set_yscale('log');axes[0].set_ylabel('Potência elétrica estimada para o tubo [W]');axes[0].set_title('Circulação: 100 W, ΔT = 5 K, tubo de 8 mm')
axes[1].set_ylabel('Capacidade térmica volumétrica [MJ/(m³ K)]');axes[1].set_title('Calor transportado por volume de fluido')
fig.suptitle('W007 · Comparação local com propriedades publicadas',fontweight='bold')
fig.text(.5,-.025,'Tubo reto de 2 m; bomba η = 30% assumida. Sem perdas de conexões/trocador; linhas apenas ligam pontos tabulados.',ha='center',fontsize=9)
for ext in ['png','svg']:fig.savefig(H/f'W007_comparacao_fluido.{ext}',dpi=170,bbox_inches='tight')
plt.close(fig)

fig,axes=plt.subplots(2,2,figsize=(12,9.5),layout='constrained')
base=read('W009_S1_carga_dt5s.csv')
for key,label,color in [('T_imersao_C','Imersão','#c05746'),('T_transporte_C','Transporte','#1a7790'),('T_bateria_C','Bateria','#537d33')]:
 axes[0,0].plot([float(x['tempo_s'])/3600 for x in base],values(base,key),label=label,color=color)
axes[0,0].set_title('Carga: banho e bateria seguem ritmos distintos')
for name,label,color in [('S4_partida_fria','Ramo bateria ≤ 20 W','#c97822'),('S7_partida_ramo_ampliado','Ramo bateria ≤ 60 W','#1a7790')]:
 r=read(f'W009_{name}_dt5s.csv');t=[float(x['tempo_s'])/3600 for x in r]
 axes[0,1].plot(t,values(r,'T_bateria_C'),label=label,color=color)
axes[0,1].axhline(0,color='grey',ls=':',lw=1);axes[0,1].set_title('Partida a −40 °C: temperatura da bateria')
for name,label,color in [('S5_radiador_falha_sem_resposta','Sem redução','#a7423d'),('S6_radiador_falha_limitador','Redução entre 55–65 °C','#c97822'),('S8_falha_limitador_antecipado','Redução entre 45–55 °C','#1a7790')]:
 r=read(f'W009_{name}_dt5s.csv');t=[float(x['tempo_s'])/3600 for x in r]
 axes[1,0].plot(t,values(r,'T_imersao_C'),label=label,color=color)
axes[1,0].axhline(60,color='grey',ls=':',lw=1,label='Limiar diagnóstico assumido: 60 °C')
axes[1,0].axvline(1,color='grey',ls='--',lw=1);axes[1,0].set_title('Rejeição bloqueada em 1 h: banho de imersão')
for a in [axes[0,0],axes[0,1],axes[1,0]]:
 a.grid(alpha=.2);a.set_xlabel('Tempo [h]');a.set_ylabel('Temperatura [°C]');a.legend(frameon=False,fontsize=8)
s=read('W009_resumo_todos.csv');s=[r for r in s if r['dt_s']=='5' and r['cenario'] in ['S5_radiador_falha_sem_resposta','S6_radiador_falha_limitador','S8_falha_limitador_antecipado']]
labels=['Sem\nredução','Redução\n55–65 °C','Redução\n45–55 °C']
actual=values(s,'E_eletronica_efetiva_Wh');removed=[320-v for v in actual]
axes[1,1].bar(labels,actual,color='#1a7790',label='Energia eletrônica efetiva')
axes[1,1].bar(labels,removed,bottom=actual,color='#d9dddf',label='Solicitação eletrônica reduzida')
for i,v in enumerate(actual):axes[1,1].text(i,v/2,f'{v:.1f}',ha='center',va='center',color='white',fontweight='bold')
axes[1,1].set_ylabel('Energia eletrônica em 4 h [Wh]');axes[1,1].set_title('Redução térmica exige reduzir a carga');axes[1,1].legend(frameon=False,fontsize=8);axes[1,1].set_ylim(0,365);axes[1,1].grid(axis='y',alpha=.2)
fig.suptitle('W009 · Rede térmica hipotética: resultados e revisões comparativas',fontweight='bold')
fig.text(.5,-.015,'Sem fluidos comerciais associados a esta rede. Sem CFD, química de bateria, gelo ou validação de hardware. Energia não equivale a throughput.',ha='center',fontsize=9)
for ext in ['png','svg']:fig.savefig(H/f'W009_transientes.{ext}',dpi=170,bbox_inches='tight')
plt.close(fig)
