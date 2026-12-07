# Comparative numerical verification

All calculations are reduced-order design-review results, not manufacturer SPICE or hardware measurements. The two variants use the same PCB, with different timing capacitors and device assumptions.

| Metric | UA741 | TL071 |
|---|---:|---:|
| Nominal frequency span | 184.40–706.84 Hz | 397.41–1578.71 Hz |
| Triangle Vpp variation (range / mean) | 2.90% | 1.21% |
| Sine Vpp variation (range / mean) | 1.86% | 0.77% |
| Maximum nominal sine THD | 3.82% | 3.67% |
| Matched-frequency point | 499.79 Hz | 497.92 Hz |
| THD at matched point | 3.77% | 3.61% |
| Nominal cases | 5/5 | 5/5 |
| Single-factor stress cases | 18/18 | 17/17 |
| Combined/matched-frequency cases | 4/4 | 4/4 |
| Static diode-sensitivity cases | 3/3 | 3/3 |

The 59 checks include nominal repetitions, sensitivity calculations and overlapping conditions; they are not 59 independent physical tests. Oscillator screening thresholds: frequency >100 Hz, period spread <2%, duty 35–65%, sine Vpp >1 V, sine THD <15%, and |sine DC| <0.5 V. These broad thresholds are design sanity criteria, not a precision instrument specification. The adjustable output is idealized by scalar multiplication, so its amplitude test is an algebraic consistency check. Load testing uses a resistor attenuation approximation only. Static mismatch sensitivity uses assumed diode saturation-current ratios of 0.5, 1 and 2; this is not a statistical tolerance model. The nominal sine is an approximation, not a low-distortion reference source.

- [All check outcomes](test-index.csv)
- [Combined corners and matched frequency](extended-checks.csv)
- [Static diode sensitivity](diode-sensitivity.csv)
- [UA741 sweep](../01-ua741/analysis/behavioral-sweep.csv) and [stress](../01-ua741/analysis/stress-tests.csv)
- [TL071 sweep](../02-tl071/analysis/behavioral-sweep.csv) and [stress](../02-tl071/analysis/stress-tests.csv)

Reproduce with each variant's `simulation/simulate.py`, then from the root `python comparison/extended_checks.py` and `python comparison/diode_sensitivity.py`. See [validation scope](../VALIDATION.md).
