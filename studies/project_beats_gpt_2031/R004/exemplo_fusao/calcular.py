#!/usr/bin/env python3
"""Reproduce a single idealized ice-to-water arithmetic example."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parent
p = json.loads((root/'entradas.json').read_text())
if p['final_water_temperature_C'] != 0 or p['initial_ice_temperature_C'] > 0:
    raise ValueError('This example ends with water at 0 C and starts with ice at or below 0 C.')
if min(p['mass_kg'], p['constant_net_absorbed_power_W'], p['ice_specific_heat_assumed_J_kg_K'], p['fusion_heat_rounded_J_kg']) <= 0:
    raise ValueError('Mass, absorbed power and thermal parameters must be positive.')
m = p['mass_kg']
sensible = m*p['ice_specific_heat_assumed_J_kg_K']*(0-p['initial_ice_temperature_C'])
latent = m*p['fusion_heat_rounded_J_kg']
total = sensible+latent
row = dict(mass_kg=m, initial_temperature_C=p['initial_ice_temperature_C'],
           final_water_temperature_C=p['final_water_temperature_C'],
           specific_heat_assumed_J_kg_K=p['ice_specific_heat_assumed_J_kg_K'],
           fusion_heat_rounded_J_kg=p['fusion_heat_rounded_J_kg'],
           net_absorbed_power_W=p['constant_net_absorbed_power_W'],
           sensible_energy_J=sensible, fusion_energy_J=latent,
           total_energy_J=total, total_thermal_energy_Wh=total/3600,
           time_s=total/p['constant_net_absorbed_power_W'])
with (root/'resultado_completo.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=row, lineterminator='\n')
    writer.writeheader()
    writer.writerow(row)
print(json.dumps(row, indent=2))
