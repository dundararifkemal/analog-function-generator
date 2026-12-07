# Analog Function Generator

A dual-variant, through-hole analog function generator for low-voltage laboratory and educational use. The circuit produces square, triangle, approximate sine and adjustable-amplitude sine outputs from a ±12 V DC supply. Both variants share the same PCB routing, with different op amps and timing capacitors.

![Connected schematic — TL071 variant](02-tl071/docs/schematic-wired.png)

*Rev D — portfolio design study. The connected drawing above is a documentation schematic; editable KiCad schematics use net labels. Numerical results are not bench measurements or fabrication approval.*

## Design alternatives

| Parameter | [UA741CP](01-ua741/README.md) | [TL071CP](02-tl071/README.md) |
|---|---:|---:|
| Operational amplifiers | 4 × UA741CP | 4 × TL071CP |
| Timing capacitor | 100 nF | 47 nF |
| Timing resistance | 33 kΩ + 100 kΩ potentiometer | 33 kΩ + 100 kΩ potentiometer |
| Supply | ±12 V DC | ±12 V DC |
| Nominal modeled frequency | 184–707 Hz | 397–1,579 Hz |
| Nominal modeled square output | 19.98 Vpp | 19.98 Vpp |
| Nominal modeled triangle output | 2.02–2.08 Vpp | 2.01–2.03 Vpp |
| Nominal modeled sine output | 5.47–5.57 Vpp | 5.45–5.49 Vpp |
| Nominal modeled sine THD | 3.66–3.82% | 3.60–3.67% |

The UA741 variant provides a lower-frequency educational alternative; the TL071 variant uses a faster FET-input op amp. Populate U1–U4 with the same device type. The timing capacitor's actual package pitch must be checked for either variant.

## Circuit operation

1. A Schmitt trigger sets the switching thresholds and produces a square wave.
2. An integrator generates the triangle wave and closes the oscillator feedback loop. The timing resistance adjusts frequency; the feedback ratio predominantly establishes triangle amplitude.
3. A nonlinear antiparallel-diode shaping network and amplifier approximate a sine wave without the original frequency-dependent low-pass shaping approach.
4. A potentiometer and buffer provide an independently adjustable sine output.

The architecture is adapted from a four-op-amp educational circuit. The redesigned oscillator aims to reduce amplitude variation across the tuning range. The output is intended for high-impedance instrument inputs, not 50 Ω loads or power delivery. See the [UA741 connected schematic](01-ua741/docs/schematic-wired.svg) and [TL071 connected schematic](02-tl071/docs/schematic-wired.svg).

## PCB implementation

![Shared PCB — conventional copper-layer colors](02-tl071/docs/pcb-combined.png)

| Layout characteristic | Rev D |
|---|---:|
| Board dimensions | 100 × 70 mm |
| Copper layers | 2 |
| Vias | 0 |
| Supply and ground traces | 1.00 mm |
| Signal and output traces | 0.70 mm |
| Minimum nominal trace–pad gap | 0.631 mm |
| Minimum nominal trace–trace gap (same layer) | 0.981 mm |
| Minimum nominal pad–pad gap | 0.840 mm |
| Minimum nominal courtyard gap | 1.510 mm |

The shared layout uses edge-accessible terminals, four M3 mounting holes, 36 mounted electrical components and two external potentiometers. Each net uses a constant trace width. The previews are generated geometry drawings, not native KiCad or 3D renders.

[Front copper](02-tl071/docs/pcb-front.png) · [Back copper](02-tl071/docs/pcb-back.png) · [Nominal layout audit](02-tl071/analysis/layout-audit.json) · [Trace widths](02-tl071/analysis/net-widths.csv)

## Numerical evaluation

| Recorded nominal metric | UA741 | TL071 |
|---|---:|---:|
| Triangle amplitude variation (range / mean) | 2.90% | 1.21% |
| Sine amplitude variation (range / mean) | 1.86% | 0.77% |
| Maximum sine THD | 3.82% | 3.67% |
| Reduced-order screening checks | 30/30 | 29/29 |

![Modeled waveforms at midrange — TL071](02-tl071/docs/waveforms-mid.png)

The 59 recorded screening checks include nominal sweeps, single-factor stress cases, combined/matched-frequency cases and static diode sensitivity. They include repeated conditions and are not independent physical tests. The model approximates op-amp dynamics and diode shaping; buffer loading, saturation recovery and real device behavior are not fully modeled. The sine output is an approximation, not a precision low-distortion reference.

[Comparison and criteria](comparison/README.md) · [All recorded outcomes](comparison/test-index.csv) · [UA741 waveforms](01-ua741/docs/waveforms-mid.png) · [Validation limitations](VALIDATION.md)

## Project files

| Folder | Contents |
|---|---|
| [01-ua741](01-ua741/README.md) | Editable KiCad project, local libraries, BOM, simulation scripts, analysis and figures |
| [02-tl071](02-tl071/README.md) | Equivalent files for the TL071 variant |
| [comparison](comparison/README.md) | Comparative numerical evaluation, scripts and CSV data |

Open the chosen variant's `kicad/FunctionGen.kicad_pro` in compatible KiCad. Project-local symbols and nominal footprints are supplied. To reproduce the independent structural checks and numerical model, run the following from that variant's directory:

```bash
python -m pip install -r requirements.txt
python tools/check_sources.py
python tools/audit_layout.py
python simulation/simulate.py
```

From the repository root, run `python comparison/extended_checks.py` and `python comparison/diode_sensitivity.py` to reproduce the additional comparison calculations. The generic SPICE decks are included for review but have not been executed in SPICE.

## Verification status and limitations

- Independent serialized schematic/PCB pin matching and nominal layout checks were rerun for both variants during release preparation.
- The 59 numerical screening outcomes from the Rev D validation stage are preserved; the full transient suite was not rerun solely for this documentation release.
- Native KiCad import, ERC/DRC, official footprint/STEP verification, manufacturer-model SPICE simulations and physical prototype testing remain outstanding.
- Use only an appropriate current-limited ±12 V DC supply and high-impedance instrument inputs. Do not manufacture the PCB before the outstanding checks are completed.

See [VALIDATION.md](VALIDATION.md) and the [library review](02-tl071/LIBRARY_REVIEW.md) for scope and next steps.

## References

- Texas Instruments: [UA741](https://www.ti.com/product/UA741), [TL071](https://www.ti.com/product/TL071). Typical device parameters inform the reduced-order model; they are not guaranteed performance limits.
- *Function Generator Circuit Design Project*, EEM 206 Electrical Circuits Laboratory, p. 4 (educational design brief supplied by the project owner). The original brief is not redistributed.
