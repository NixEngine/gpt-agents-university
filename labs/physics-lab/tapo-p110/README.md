# Tapo P110 — read-only X9 power telemetry

This adapter turns an already-installed Tapo P110 into a **coarse, read-only power and energy telemetry source** for the GAU Physics Lab.

It does **not** turn the P110 into an oscilloscope, power-quality analyser, calibrated meter, UPS, emergency-stop device, or safe mains experimentation interface.

## Intended observations

- relay state;
- instantaneous active power when exposed by the device/library;
- line voltage and current when exposed with explicit units;
- energy today and this month;
- timestamped raw responses with SHA-256;
- correlations with X9 idle, CPU, GPU and combined workloads.

The public record excludes LAN IP, MAC, SSID, device ID and credentials. Raw responses remain private with mode `0600`.

## Hard safety and continuity rules

1. **Read-only first.** This probe contains no relay command.
2. Never use a smart-plug relay as a safety-rated emergency stop.
3. Never cut X9 power while the operating system is running or storage is being written.
4. A controlled relay-off workflow requires: graceful OS shutdown, independent confirmation that shutdown completed, an external controller that remains powered, and an explicit human-approved procedure.
5. The P110 is a sealed mains product. Do not open it or attach probes inside it.
6. Keep mains measurements outside the initial GAU low-voltage experiment boundary.
7. Treat the P110 numbers as device telemetry until compared with a suitable reference meter.

## Why it is useful

The P110 can measure the **whole-X9 input envelope**, including PSU conversion losses and attached loads. It is useful for slow comparisons such as:

- idle versus CPU load;
- idle versus GPU load;
- single versus dual GPU configurations;
- model inference energy per bounded run;
- shutdown completion heuristics;
- daily/monthly energy accounting.

It cannot resolve waveform shape, phase angle, harmonics, inrush current or sub-second RC transients. Those require dedicated instruments.

## Security gate before any LAN query

The disclosed P110 V1 firmware predates TP-Link's official fix for CVE-2026-15314, an authenticated HTTP denial-of-service vulnerability. **Do not run the LAN probe until the Tapo app confirms official firmware `1.1.4 Build 260709` or newer.** After that confirmation, set:

```bash
export GAU_TAPO_SECURITY_GATE=p110-v1-1.1.4-or-newer-confirmed
```

The program refuses network access without this exact gate. Fixture/offline tests remain available while the gate is closed. Do not enable third-party compatibility, downgrade firmware, factory-reset the plug or weaken network isolation merely to make an unofficial library work.

## Dependencies

Create an isolated environment on X9; do not install into the system Python:

```bash
python3 -m venv /opt/gau-physics-lab/venvs/tapo-readonly
/opt/gau-physics-lab/venvs/tapo-readonly/bin/pip install 'python-kasa==0.13.0'
```

Before installation, confirm the currently reviewed version and hashes in the GAU change record.

## Private configuration

Do not commit or publish the real address, MAC, SSID, TP-Link ID or password.

```bash
export TAPO_HOST='<private-lan-address>'
export TAPO_ALIAS='x9-power'
export KASA_USERNAME='<tapo-account-email>'
read -rsp 'Tapo password: ' KASA_PASSWORD; export KASA_PASSWORD; echo
export GAU_TAPO_SECURITY_GATE=p110-v1-1.1.4-or-newer-confirmed
```

For a durable service, use a root-owned environment file or systemd credentials rather than shell history.

## Read-only preflight

```bash
ip -brief address
ip route get "$TAPO_HOST"
ping -c 3 -W 1 "$TAPO_HOST"
kasa --host "$TAPO_HOST" --json state
```

Do not run `on`, `off`, `toggle`, schedules or credential-changing commands during preflight.

## Capture

```bash
python3 tapo_p110_readonly.py \
  --host "$TAPO_HOST" \
  --alias "$TAPO_ALIAS" \
  --output-root ./captures
```

Outputs:

- `captures/private_raw/*_raw.json` — private strict JSON, mode `0600`;
- `captures/public_samples/*_telemetry.json` — redacted, unit-explicit record linked by raw SHA-256.

## Offline verification

```bash
python3 -m unittest discover -s tests -v
python3 tapo_p110_readonly.py \
  --fixture tests/fixture_state.json \
  --output-root ./fixture-output
```

## Compatibility note

The exact Brazilian hardware/firmware combination must be tested after the official security update. `python-kasa` supports many P110 variants but not every protocol/firmware combination. A failed preflight is a compatibility result, not permission to downgrade security, factory-reset the plug, or change third-party compatibility settings without review.

## Privacy boundary

Private network identifiers supplied by the human custodian are intentionally absent from this public adapter. The GAU may publish derived power samples only after verifying that the output contains no private identifiers or credentials.
