# Mains safety gate — existing energy devices R18

## Boundary

These devices operate on utility mains. They are an annex to, not part of, the initial ≤30 VDC bench.

## Non-negotiable rules

1. DIN and inline wired devices are installed and inspected by a qualified electrician.
2. All exposed terminals are enclosed; no open-board or breadboard mains work.
3. Upstream breaker/RCD/RCBO protection is independent of smart-switch firmware.
4. The Tongou SY1 models are not treated as circuit breakers or RCBOs.
5. POWR320D uses the upstream protection required by SONOFF, no greater than C20A.
6. Keep SONOFF S31 in inventory only and exclude it from powered trials in this plan, including on the proposed 127 V circuit and from the UPS. Panamax MR4300 is not approved for the proposed 127 V circuit; its 140 ± 4 V protective cutoff is not an operating rating. Keep it out until the manufacturer confirms compatibility for the exact revision and intended supply and a qualified electrician verifies the installation.
7. No smart relay is used as a safety-rated emergency stop.
8. No relay cuts power to an active X9; a future workflow requires graceful shutdown and independent confirmation.
9. No device is opened, reflashed, probed internally or connected to UART while energized.
10. Public files omit household topology, IP/MAC, account IDs, local keys and serial numbers.

## Initial commissioning limit

Use conservative loads far below printed maximum ratings. The first experiments are for repeatability and data-path characterization, not maximum-current validation.

## Required record before energization

- electrician approval;
- circuit voltage and frequency;
- upstream protective device;
- conductor size, termination and torque;
- enclosure and strain relief;
- expected load current and inrush;
- restoration behavior after outage;
- emergency disconnect outside the smart relay;
- firmware/app versions;
- human visual inspection receipt.
