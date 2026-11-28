# Comparative plan — existing mains energy devices R18

## Goal

Characterize repeatability and relative disagreement among existing devices without presenting any of them as a calibrated reference.

## Safety gate

No test begins until an electrician has approved the fixture, enclosure, upstream protection, earthing, conductor size and terminal torque. The low-voltage GAU laboratory and this mains annex remain separate.

## Stage 0 — inventory

For each device, privately record:

- serial number and photographs;
- exact hardware and firmware version;
- app/ecosystem account and region;
- physical condition, terminals and enclosure;
- certificates and manuals available;
- power-on state, thresholds and restoration behavior;
- whether the device is paired, reset or still factory-new.

Public records use aliases only.

## Stage 1 — commissioning without X9

Use one factory-enclosed, low-power, predominantly resistive load on a verified circuit. Do not use X9 as the first commissioning load.

For every meter:

1. record no-load/self-consumption state;
2. energize the same load for a fixed warm-up interval;
3. collect at least 30 timestamped readings or the longest history the app permits;
4. repeat the run three times;
5. preserve app exports/screenshots and raw API responses separately;
6. calculate mean, median, standard deviation, missingness and update cadence;
7. report relay or network interruptions as failures, not discardable noise.

## Stage 2 — sequential comparison

Run the same load sequentially through:

1. P110, after its firmware gate;
2. S31, only on verified 127 V;
3. POWR320D;
4. Tongou JWT.

Do not stack all smart relays in series initially. Sequential runs avoid adding multiple relay contacts and standby loads to the same measurement path.

## Stage 3 — two load classes

- **Resistive reference-like load:** factory-enclosed lamp/heater at conservative power.
- **Electronic load:** a certified power supply or charger, to observe how readings diverge for a non-sinusoidal current waveform.

The devices do not expose sufficient information to infer waveform shape, harmonics or phase angle. Differences are documented without assigning a cause unless another instrument measures it.

## Stage 4 — reference comparison

Only after the workflow is stable, compare against a suitable reference power analyser or calibrated meter. Until then, results are relative comparisons.

## Metrics

- update interval distribution;
- missing/duplicated samples;
- steady-state power mean and variance;
- energy accumulation error between repeated fixed-duration runs;
- disagreement matrix between devices;
- relay state consistency;
- network/cloud dependence;
- firmware and app version effects.

## Decision rule

The best GAU telemetry device is not necessarily the one reporting the most digits. Prefer the device with:

- stable repeatability;
- exportable or scriptable data;
- explicit units;
- preserved raw responses;
- safe installation;
- predictable update cadence;
- least dependence on opaque transformations.
