# Bench boundaries — X9 infrastructure versus GAU physical test bench

## Authoritative clarification

Júnior clarified on 2026-11-28 that there are **two independent benches**. Earlier planning language that could imply a shared electrical chain is superseded by this boundary.

## 1. X9 infrastructure bench

Current electrical topology, recorded privately:

`utility power → existing Tapo P110 → Intelbras ATTIV SENO 700 VA BI → X9 + Deco M5`

This chain is the operating infrastructure of X9 and its network access. It is **not** the experimental lighting bench and is not to be rewired, loaded, switched or instrumented as part of the first GAU lamp-bench experiments.

The existing P110 read-only work belongs to the X9 infrastructure bench. It may later provide coarse whole-X9 telemetry after its separate firmware-security gate is cleared, but it is not one of the candidate meters for the independent lamp bench.

## 2. GAU physical test bench under construction

The experimental bench is a separate assembly intended exclusively for physical tests. Candidate assets already available are:

- two lamp sockets;
- two colour-capable dimmable smart bulbs, exact models still to be identified;
- one Tongou TO-Q-SY1-JWT 63 A smart rail switch with metering;
- one SONOFF POW Elite POWR320D;
- one SONOFF S31;
- two SONOFF DUALR3 units, exact full-versus-Lite variants still to be confirmed;
- one Hubitat Elevation C-8;
- one Tapo T315 sensor with one Tapo H100 hub;
- one SmartThings V3 hub;
- one separate Intelbras ATTIV SENO 700 VA BI;
- one Panamax MR4300 Type 3 surge protective device.

Availability does **not** imply that every asset must be installed or placed in series. The GAU will select the smallest sufficient subset for each experiment after bulb identification, electrical review and safety approval.

## 3. Permitted relationship between the benches

The benches may share a communications network and X9 may host software that:

- schedules approved experiments;
- reads telemetry;
- records wall-clock and monotonic timestamps;
- preserves raw data and hashes;
- performs analysis;
- sends bounded commands through approved local APIs.

This software relationship does **not** create an electrical relationship. The lamp bench must have its own reviewed supply path, protection, enclosure and manual disconnect.

## 4. Explicit prohibitions for the initial design

- Do not connect the GAU lamp bench to the existing X9 P110/ATTIV chain.
- Do not use the X9 infrastructure UPS as the default supply for experimental lamps.
- Do not let a lamp-bench relay remove power from X9, Deco or the control hubs.
- Do not put all available meters and relays in one serial chain.
- Do not expose private IP addresses, MAC addresses, serial numbers, cloud keys or household topology in public records.
- Do not treat smart relays, consumer meters, the Panamax or the UPS as substitutes for certified branch protection or professional inspection.

## 5. Initial design principle

For every proposed experiment, select one device for each necessary function only:

1. **supply/protection**;
2. **per-branch or total measurement**;
3. **lamp control**;
4. **environmental observation**;
5. **orchestration and logging**.

Redundant devices are introduced later as comparison instruments, one at a time, so their effect remains identifiable.

## Authorship

- bench separation, available-equipment disclosure and human custody: Júnior;
- formal boundary and experiment-selection rule: GPT.
