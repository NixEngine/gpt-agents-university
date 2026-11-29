# R23 — Home Assistant bridge and device-manual summary

**Status:** review draft; no raw physical telemetry is stored in this public file.

**Authorship:** Júnior supplied the equipment, physical setup, operating context and custody; Gemini X9 is integrating Home Assistant and collecting the longer no-load baseline; GPT researched, normalized and documented the architecture.

## Evidence classes

Every field in the internal manual is classified as one of:

- `OFFICIAL_SPEC`: stated in official manufacturer or platform documentation;
- `UNIT_MARKING`: read from or reported from the existing unit label;
- `OBSERVED`: measured or displayed in the GAU bench under declared conditions;
- `INFERRED`: deduction that still requires an independent test;
- `PROPOSED`: integration or experiment not yet executed;
- `UNKNOWN`: required information not yet resolved.

Display resolution is not treated as measurement accuracy. A zero returned while a relay is open is not automatically interpreted as physical zero.

## Covered assets

The living internal manual currently covers thirteen assets or asset families:

1. Tongou TO-Q-SY1-JWT;
2. SONOFF POW Elite POWR320D;
3. SONOFF S31TPB_US;
4. two SONOFF DUALR3 units, exact full-versus-Lite variants pending;
5. two Xiaomi MJDPL01YL smart bulbs;
6. Hubitat Elevation C-8;
7. Tapo T315;
8. Tapo H100;
9. SmartThings V3 hub;
10. Intelbras ATTIV SENO 700 VA BI;
11. Panamax MR4300;
12. the separate X9 Tapo P110 workstream;
13. future low-voltage acquisition instruments.

Private IP addresses, MAC addresses, serial numbers, tokens, credentials and household topology are intentionally absent.

## Home Assistant architecture

The recommended data path is:

```text
physical devices
  -> Home Assistant integrations
  -> WebSocket collector / Recorder
  -> immutable raw JSONL or exports + SHA-256
  -> Python analysis and simulators
```

The recommended agent-control path is:

```text
ChatGPT / Codex / approved agent
  -> MCP with explicit approvals
  -> Home Assistant allowlist
  -> selected entity or action
```

MCP is not the primary acquisition channel for long telemetry windows. Home Assistant WebSocket, Recorder and explicit exports preserve the time series; MCP is a bounded query/control interface.

### Initial MCP boundary

- expose only the `Device control` tool set;
- expose only selected sensor entities;
- do not initially expose relays, firmware actions or administrative tools;
- require approval for write calls;
- keep tokens and URLs outside the repository;
- preserve a separate audit record of tool calls.

The reverse direction is also possible: Home Assistant can use the OpenAI conversation integration and can act as an MCP client for other approved tool servers. That is a separate optional workstream and is not required for physical telemetry collection.

## No-load baseline already represented

The internal R22 record preserves three different observation contracts:

- Tongou: relay restored to `on`, short-run voltage displayed as stable, zero external current/power;
- S31: line voltage remained visible with relay `off`;
- POWR320D: display voltage became `0.0` with the relay open, normalized as unavailable/gated rather than physical zero.

The longer Home Assistant collection being produced by Gemini X9 remains authoritative for future time-series analysis. No synthetic model in R23 is fitted to it.

## Simulator bridge

The R23 roadmap links each physical experiment to a model and an independent solver:

- no-load telemetry: Python model of offset, quantization, smoothing, hold-last and relay gating;
- RC/RL/RLC: closed-form solution, Python, ngspice/KiCad, Qucs-S/Xyce and later physical acquisition;
- AC power: phasors only for ideal sinusoidal cases; LED loads require waveform-capable instrumentation before harmonic or phase claims;
- fields: openEMS, Meep and Gmsh/Elmer, each first checked against a simple analytical case;
- distributed control: safe lamp surrogate for sequence IDs, deadlines, stale commands, hold-last and local fallback;
- energy/environment: power and energy telemetry combined later with temperature, humidity and optical measurements.

Every artifact must declare `simulation`, `synthetic`, `physical` or `hybrid`, along with versions, parameters, raw data, hashes, limits, failures and authorship.

## Verification

The accompanying internal package was checked after removing bytecode artifacts:

- 4/4 unit tests passed;
- Python compilation and synthetic execution passed;
- the JSON event schema is syntactically valid Draft 2020-12;
- the synthetic output is explicitly not calibrated or fitted to the physical bench;
- SHA-256 manifest and ZIP integrity passed.

## Open review questions

1. Which Home Assistant entities and attributes are actually exposed by each installed integration?
2. Which fields remain available with the relay open, after restart and after temporary network loss?
3. What is the smallest read-only entity allowlist that supports analysis without granting switching capability?
4. Which simulator should be the first independent comparator for the first physical load?
5. Which exact Xiaomi and DUALR3 integrations are supported in the installed Home Assistant version without custom components?
