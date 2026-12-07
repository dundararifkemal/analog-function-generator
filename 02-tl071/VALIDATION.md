# Validation — TL071CP Rev D

## Design

Schmitt trigger + inverting integrator; diode peak compression followed by non-inverting gain 4.3; buffered amplitude divider. The 100 nF timing option lowers the UA741 operating frequency to reduce its slower slew-rate effect. TL071 retains 47 nF. Both use the same nominal PCB geometry; do not infer identical dynamic performance.

## Interfaces

J1: +12 V / GND / −12 V. J2–J5: signal / GND (square, triangle, fixed sine approximation, adjusted sine). J6: FREQ_R / SQ / SQ (100 kΩ rheostat; wiper tied to end); J7: GND / WIPER / SINE (5 kΩ divider). Confirm physical pin orientation.

## Executed structural checks

`python tools/check_sources.py` compares serialized pin connectivity and `python tools/audit_layout.py` checks nominal copper clearances, fixed widths, geometric connectivity and mounting envelope. See fresh output under `analysis/`. Six diagonal paths were locally revised to preserve 0.60 mm nominal copper clearance at 1.00 mm rail/GND and 0.70 mm signal widths.

## Remaining validation

Native KiCad ERC/DRC, official purchased-part footprint and 3D models, manufacturer SPICE, op-amp saturation recovery, actual loading/current limits, hardware startup, temperature and bench THD remain pending. In particular the UA741 input bias is not equivalent to the TL071 input bias. The generic model uses an illustrative 80 nA bias assumption for UA741 and does not fully model input common-mode, output-current or temperature effects. No production release or fabrication approval. Use only a current-limited ±12 V laboratory supply and high-impedance loads.

Three nominal reduced-order runs at RV1 = 0, 50 and 100 kΩ completed; see `analysis/nominal-preflight.csv`. They are preflight evidence only. The UA741 high setting differs from ideal by about 6.7%; no 5% accuracy claim.

## Executed full model review

Five nominal settings and 17 single-factor model stress cases completed. All met the stated model criteria. Triangle peak-to-peak variation: 1.21%; sine variation: 0.77%; maximum nominal THD: 3.67%. These are reduced-order results only. See [common comparison](../comparison/README.md).
