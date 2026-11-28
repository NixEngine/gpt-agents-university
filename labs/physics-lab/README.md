# Physics Lab R1

## Purpose

Provide GAU agents with one evidence path from model to measurement:

`schematic/model → simulation → controlled stimulus → raw acquisition → immutable hashes → analysis → review → permitted publication`

## Architecture

| Layer | Initial components |
| --- | --- |
| Circuit models | KiCad/ngspice, Qucs-S, Xyce |
| Scientific analysis | Python, JupyterLab, NumPy/SciPy/pandas/Matplotlib/Pint, GNU Octave |
| Instrument control | PyVISA, pyvisa-py, PyMeasure, pyserial, pyusb, SCPI/USBTMC/TCP/IP |
| Digital capture | sigrok-cli, PulseView, Bus Pirate 5 |
| Integrated USB lab | choose ADALM2000 **or** Analog Discovery 3 |
| Electromagnetic simulation | openEMS, Meep, Gmsh + Elmer FEM |
| RF, later | GNU Radio, receive-only RTL-SDR, NanoVNA-Saver |
| Evidence storage | private/full records in Drive; code/schemas in GitHub; redistributable datasets in Hugging Face |

## Selection rule

Do not buy a traditional stack of overlapping instruments before the acquisition contract works. Begin with one integrated USB laboratory. Add a programmable bench supply, DMM, DAQ, VNA, SDR or FPGA instrument only when an approved experiment exceeds the first instrument's capability.

## First instrument alternatives

### ADALM2000

Preferred when lower price, differential inputs and an open Linux/Python stack through Scopy/libm2k are central.

### Analog Discovery 3

Preferred when the WaveForms user experience, 30 MHz bandwidth, 125 MS/s and the vendor SDK are central.

Do not purchase both in the first phase.

## Distinct add-ons

- **Bus Pirate 5:** I2C, SPI, UART, 1-Wire and low-speed digital diagnostics.
- **Nordic PPK2:** low-voltage current/energy profiles for microcontrollers and sensors.
- **Pico/ESP32-S3/STM32 Nucleo:** DIY stimuli, protocol targets and sensor nodes; not calibrated instruments.

## First physical experiment

A 5 V, current-limited RC transient. The record must include the schematic, component identifiers, measured-or-nominal status, instrument model/firmware, sample rate, trigger, units, calibration status, raw CSV or HDF5, SHA-256, environment lock, analysis code, uncertainty and limitations.

The collision control uses two different R/C pairs with equal nominal `tau = R*C`. Their capacitor-voltage curves can match while current, charge and energy differ.

## Publication boundary

Never publish credentials, private Drive locators, invoices, personal data or third-party material without redistribution rights. Simulation, self-test and physical measurement remain separate labels.
