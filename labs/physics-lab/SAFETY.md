# Physics Lab R1 Safety Boundary

## Authorized initial scope

- logic levels and SELV / extra-low-voltage circuits;
- no more than 30 VDC at the experiment fixture;
- current-limited sources and energy-limited capacitors/batteries;
- receive-only RF;
- USB or Ethernet instruments with documented grounding.

## Outside R1

Do not connect the initial USB instruments directly to:

- utility mains, outlets, UPS inverter outputs or the primary side of computer power supplies;
- microwave ovens, CRTs, ignition systems, Tesla coils or unknown high-voltage sources;
- large battery packs or high-energy capacitors;
- CAT II/III/IV circuits without a later protocol introducing correctly rated isolated instruments, probes, PPE and review;
- transmit-capable RF chains without dummy loads or shielding and a regulatory check.

## Grounding

Assume every USB instrument ground is connected to X9 and protective earth unless the manufacturer explicitly documents galvanic isolation. Never attach a grounded probe clip to an unknown or mains-referenced node.

## Required pre-energization record

Every physical experiment declares:

1. maximum expected voltage, current and stored energy;
2. current limit and fuse strategy;
3. earth-referenced nodes;
4. instrument input limits and probe attenuation;
5. emergency disconnect;
6. a human visual wiring inspection before power is applied.

Agent-generated wiring plans are proposals until physically inspected. Software checks supplement, but never replace, component ratings and human custody of energized hardware.
