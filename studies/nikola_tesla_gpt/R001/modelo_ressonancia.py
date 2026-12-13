"""Explorações sintéticas de ressonância; não reproduzem um aparelho histórico.

Python 3 + numpy + matplotlib. Tensões/correntes fasoriais são RMS.
Saídas completas: varredura acoplada e transiente de um modo linear.
"""
from pathlib import Path
import csv, json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'simulacao'
OUT.mkdir(exist_ok=True)
f0, L, R1, R2, RL, V = 100000.0, 100e-6, 0.5, 0.5, 5.0, 1.0
C = 1 / ((2 * math.pi * f0)**2 * L)
freq = np.linspace(70000, 130000, 2401)
ks = [0.0, 0.01, 0.03, 0.1, 0.3]
rows, summary = [], []
fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
max_residual = 0.0
for k in ks:
    w = 2 * np.pi * freq
    Z1 = R1 + 1j * (w * L - 1/(w * C))
    Z2 = R2 + RL + 1j * (w * L - 1/(w * C))
    M = k * L
    I1 = V / (Z1 + (w * M)**2/Z2)
    I2 = -1j * w * M * I1 / Z2
    pin = np.real(V * np.conj(I1))
    p1, p2, pl = R1*abs(I1)**2, R2*abs(I2)**2, RL*abs(I2)**2
    residual = pin - p1 - p2 - pl
    eta = pl/pin
    max_residual = max(max_residual, float(np.max(abs(residual))))
    assert np.all(pin > 0) and np.all(eta >= 0) and np.all(eta <= 1)
    assert np.max(abs(residual)) < 1e-12
    if k == 0:
        assert np.all(I2 == 0) and np.all(pl == 0)
    i0, imax = int(np.argmin(abs(freq-f0))), int(np.argmax(pl))
    degenerate = bool(np.all(pl == pl[0]))
    summary.append(dict(k=k, p_load_at_f0_W=float(pl[i0]), eta_at_f0=float(eta[i0]),
                        max_load_W=float(pl[imax]), frequency_max_load_Hz=None if degenerate else float(freq[imax]),
                        maximum_status='degenerate_flat_curve' if degenerate else 'grid_maximum',
                        eta_at_max_load=float(eta[imax])))
    for i, f in enumerate(freq):
        rows.append([k,f,I1[i].real,I1[i].imag,I2[i].real,I2[i].imag,pin[i],p1[i],p2[i],pl[i],eta[i],residual[i]])
    ax[0].plot(freq/1000, pl, label=f'k = {k:g}')
    ax[1].plot(freq/1000, eta*100)
ax[0].set(xlabel='Frequência (kHz)',ylabel='Potência na carga (W)',title='Fonte ideal de 1 V RMS')
ax[1].set(xlabel='Frequência (kHz)',ylabel='Eficiência do circuito (%)',title='P carga / P entrada no circuito')
for a in ax:a.grid(alpha=.25)
ax[0].legend()
fig.suptitle('Modelo sintético: duas malhas RLC acopladas')
fig.tight_layout()
fig.savefig(OUT/'ressonadores.png',dpi=160)
fig.savefig(OUT/'ressonadores.svg')
plt.close(fig)
with (OUT/'varredura_completa.csv').open('w',newline='') as h:
    wr=csv.writer(h);wr.writerow(['k','frequency_Hz','I1_re_A','I1_im_A','I2_re_A','I2_im_A','P_input_W','P_R1_W','P_R2_W','P_load_W','eta','power_residual_W']);wr.writerows(rows)

# Envelope: da/dt = -(gamma + i*delta)*a + F. |a|^2 em joules.
gamma,F=1000.0,1.0
t=np.linspace(0,0.01,10001)
tr=[]
fig,ax=plt.subplots(figsize=(7.3,4.3))
for delta in [0.0,1000.0,5000.0]:
    z=gamma+1j*delta
    a=F/z*(-np.expm1(-z*t))
    derivative=F*np.exp(-z*t)
    U=abs(a)**2
    source=2*np.real(F*np.conj(a))
    loss=2*gamma*U
    residual=2*np.real(np.conj(a)*derivative)-source+loss
    assert np.max(abs(residual)) < 1e-12
    for i,ti in enumerate(t):tr.append([delta,ti,a[i].real,a[i].imag,U[i],source[i],loss[i],residual[i]])
    ax.plot(t*1000,U*1e6,label=f'Dessintonia Δ = {delta:g} rad/s')
ax.set(xlabel='Tempo (ms)',ylabel='Energia armazenada (µJ)',title='Acúmulo coerente com perdas: modelo de um modo')
ax.grid(alpha=.25);ax.legend();fig.tight_layout()
fig.savefig(OUT/'acumulo.png',dpi=160);fig.savefig(OUT/'acumulo.svg');plt.close(fig)
with (OUT/'transiente_completo.csv').open('w',newline='') as h:
    wr=csv.writer(h);wr.writerow(['detuning_rad_s','time_s','a_re_sqrtJ','a_im_sqrtJ','energy_J','drive_power_W','loss_power_W','energy_rate_residual_W']);wr.writerows(tr)
result={'kind':'synthetic_analytical_models','hardware_run':False,
 'steady_state':{'f0_Hz':f0,'L_H':L,'C_F':C,'R1_ohm':R1,'R2_ohm':R2,'RL_ohm':RL,'source_Vrms':V,'rows':len(rows),'results':summary,'max_balance_residual_W':max_residual},
 'transient':{'gamma_s_inv':gamma,'drive_sqrtJ_per_s':F,'resonant_energy_limit_J':(F/gamma)**2,'amplitude_time_constant_s':1/gamma,'free_energy_decay_time_constant_s':1/(2*gamma),'time_to_95_percent_resonant_energy_s':-math.log(1-math.sqrt(.95))/gamma,'rows':len(tr)},
 'limits':['No geometry-to-coupling identification','No Earth propagation or historical apparatus reconstruction','Ideal sinusoidal source, no inverter efficiency','Constant linear losses, no spark gaps or corona','No experiment with physical hardware','The two examples are not calibrated to each other','Envelope energy is cycle-averaged; not instantaneous carrier energy'],
 'checks':['Passive steady-state balance at every frequency','Zero transfer when coupling is zero','Efficiency in [0,1]','Differential energy balance of the transient envelope']}
(OUT/'RESULTADOS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
