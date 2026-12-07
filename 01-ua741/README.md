# UA741CP function generator — Rev D

Independent low-voltage ±12 V educational design. Four UA741CP DIP-8 devices, square/triangle/sine approximation/adjustable sine, shared two-layer 100 × 70 mm PCB geometry. C1 = 100n film, R1 = 33 kΩ and external RV1 = 100 kΩ linear; external RV2 = 5 kΩ linear.

![Wired schematic](docs/schematic-wired.png)

![PCB](docs/pcb-combined.png)

- Open `kicad/FunctionGen.kicad_pro` for the editable schematic and PCB.
- [BOM](analysis/bom.csv), [pin netlist](analysis/pin-netlist.csv), [geometry audit](analysis/layout-audit.json), [trace classes](analysis/net-widths.csv).
- [Front copper](docs/pcb-front.png), [back copper](docs/pcb-back.png).
- `simulation/simulate.py` is a reduced-order model; `simulation/function-generator.cir` is an unexecuted generic SPICE deck. Not a manufacturer model.
- [Validation scope](VALIDATION.md) and [library limitations](LIBRARY_REVIEW.md).

The source schematic uses net labels; the connected drawing is documentation. Use high-impedance test instruments (≥100 kΩ preferred); not a 50 Ω or power output. No native CAD, vendor SPICE or physical validation is claimed.

[Three-point numerical preflight](analysis/nominal-preflight.csv). Full sweep: [five nominal settings](analysis/behavioral-sweep.csv), [18 model stress cases](analysis/stress-tests.csv), [summary](analysis/simulation-summary.json). All met the stated reduced-order criteria. [Waveform at midrange](docs/waveforms-mid.png).
