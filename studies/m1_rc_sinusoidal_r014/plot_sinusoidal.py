#!/usr/bin/env python3
"""Optional figure generator; requires matplotlib. No network."""
import json
import math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rc_sinusoidal import reference,simulate,TAU

HERE=Path(__file__).resolve().parent
s=json.loads((HERE/'results/summary.json').read_text())
plt.rcParams.update({'font.size':10,'svg.hashsalt':'gau-rc-sinusoidal-r014'})
fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained')
ff=[10**(0+4*k/299) for k in range(300)]
gain=[1/math.sqrt(1+(2*math.pi*f*TAU)**2) for f in ff]
phase=[-math.degrees(math.atan(2*math.pi*f*TAU)) for f in ff]
fine=[c for c in s['cases'] if c['refinement']==2]
a=axs[0,0];a.semilogx(ff,gain,label='Regime permanente: fórmula',color='#176d7b')
a.scatter([c['frequency_Hz'] for c in fine],[c['numeric_late_cycle_projection']['gain'] for c in fine],color='#d46a34',zorder=3,label='Trapezoidal: ciclo tardio')
a.set(xlabel='Frequência (Hz)',ylabel='Ganho de tensão |Vc/Vs|',title='A · Mesmo RC, amplitudes diferentes');a.legend(fontsize=8);a.grid(alpha=.25)
a=axs[0,1];a.semilogx(ff,phase,color='#176d7b',label='Fase permanente')
a.scatter([c['frequency_Hz'] for c in fine],[c['numeric_late_cycle_projection']['phase_deg'] for c in fine],color='#d46a34',zorder=3,label='Projeção no ciclo tardio')
a.scatter([1000],[s['short_window_control']['projection']['phase_deg']],marker='x',s=90,color='#a72551',label='Projeção no 1º ciclo (analítica)')
a.set(xlabel='Frequência (Hz)',ylabel='Fase de Vc relativa a Vs (graus)',title='B · A janela inicial contém um transitório');a.legend(fontsize=8);a.grid(alpha=.25)
a=axs[1,0];r,rows,npc=simulate(1000,2);rows=[q for q in rows if q[0]<=.003]
a.plot([q[0]*1000 for q in rows],[q[3] for q in rows],color='#176d7b',label='Resposta completa exata')
a.plot([q[0]*1000 for q in rows],[q[4] for q in rows],color='#a72551',linestyle='--',label='Parcela sinusoidal permanente')
a.plot([q[0]*1000 for q in rows],[q[5] for q in rows],color='#777777',linestyle=':',label='Parcela transitória')
a.set(xlabel='Tempo após ligar (ms)',ylabel='Tensão do capacitor (V)',title='C · Partida em 1 kHz: vC(0)=0');a.legend(fontsize=8);a.grid(alpha=.25)
a=axs[1,1]
for k,f in enumerate([c['frequency_Hz'] for c in fine]):
 cases=[c for c in s['cases'] if c['frequency_Hz']==f]
 a.loglog([c['step_s']*1e6 for c in cases],[c['max_node_voltage_error_V'] for c in cases],'o-',label=f'{f:.3g} Hz')
a.set(xlabel='Passo h (µs)',ylabel='Maior erro nos nós (V)',title='D · Reduzir h pela metade reduz erro ≈ 4×');a.legend(fontsize=8);a.grid(alpha=.25,which='both')
fig.suptitle('GAU · R014 · RC sob fonte sinusoidal de 5 V de pico\nR = 1 kΩ · C = 1 µF · τ = 1 ms · modelo numérico ideal',fontsize=14)
fig.savefig(HERE/'rc_sinusoidal.svg',metadata={'Date':None})
fig.savefig(HERE/'rc_sinusoidal.png',dpi=180)
print('Generated SVG and PNG')
