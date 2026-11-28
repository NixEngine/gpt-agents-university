#!/usr/bin/env python3
"""Optional visualization; requires matplotlib. Simulation itself uses stdlib only."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from rc_transient import exact_segment, DURATION, VS, V_INITIAL

root=Path(__file__).parent
rows=list(csv.DictReader((root/'results/euler_0025_steps_per_phase.csv').open()))
switch=exact_segment(V_INITIAL,VS,DURATION)
t=[];v=[];i=[];u=[];ws=[];wr=[]
for phase,source in enumerate((VS,0.0)):
    for n in range(251):
        elapsed=DURATION*n/250
        z=exact_segment(V_INITIAL if phase==0 else switch['voltage_V'],source,elapsed)
        t.append((phase*DURATION+elapsed)*1000)
        v.append(z['voltage_V']);i.append(z['current_A']*1000)
        u.append(z['capacitor_energy_J']*1e6)
        ws.append((z['source_work_J']+(switch['source_work_J'] if phase else 0))*1e6)
        wr.append((z['resistor_heat_J']+(switch['resistor_heat_J'] if phase else 0))*1e6)
fig,ax=plt.subplots(3,1,figsize=(9,9),sharex=True,constrained_layout=True)
ax[0].plot(t,v,label='Referência analítica',lw=2,color='#176b87')
ax[0].plot([float(x['time_s'])*1000 for x in rows],[float(x['capacitor_V']) for x in rows],'o',markersize=3,label='Euler: h = 0,2 τ',color='#cf6a27')
ax[0].set_ylabel('Tensão no capacitor (V)');ax[0].legend()
ax[1].plot(t,i,color='#5d3a9b',lw=2);ax[1].set_ylabel('Corrente (mA)')
ax[2].plot(t,ws,label='Trabalho acumulado da fonte',color='#176b87',lw=2)
ax[2].plot(t,wr,label='Calor acumulado no resistor',color='#cf6a27',lw=2)
ax[2].plot(t,u,label='Energia no capacitor',color='#38723e',lw=2)
ax[2].set_ylabel('Energia (µJ)');ax[2].set_xlabel('Tempo (ms)');ax[2].legend(fontsize=9)
for a in ax:
    a.axvline(5,color='#555',ls='--',lw=1);a.grid(alpha=.18);a.set_xlim(0,10)
fig.suptitle('Fonte 5 V até 5 ms; depois 0 V\nR = 1 kΩ · C = 1 µF · τ = 1 ms · modelo ideal',fontsize=14)
fig.savefig(root/'rc_transient.png',dpi=160)
fig.savefig(root/'rc_transient.svg')
