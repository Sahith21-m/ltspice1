----------------------
final readme file
----------------------
# EC2L104 – LTspice Exercise: SPICE Modelling of the 65 nm n-MOSFET

**Course:** EC2L104 – Introduction to EDA Tools (Course Faculty: Dr. Akshay K)
**Department:** Electronics and Communication Engineering, School of Electrical and Electronics Sciences, IIT Bhubaneswar
**Author:** M Sahith (Sahith Mantripragada) · Roll No. 25EC01021

This repository holds everything for the Module 7 exercise (S1–S8) of *A Beginner's Manual to SPICE Modelling in LTspice*: the LTspice schematics, the modified PTM model cards, the exported data (`.csv` / `.txt`), the Python scripts that process them, and the generated figures.

The device studied is the **65 nm n-MOSFET of the Predictive Technology Model (PTM)**, described by a **BSIM4 (LEVEL = 54)** model card, first in its nominal form and then with one parameter varied at a time. A CMOS inverter is simulated at the end. Currents are quoted per micrometre of width because every transistor uses `W = 1 µm`.

---

## Table of contents

| Exercise | Topic |
|---|---|
| [Set-up](#set-up-and-tools) | Tools, test benches and extraction methods |
| [S1](#s1--reading-the-model-card) | Leff, Weff, Cox and operating-point current |
| [S2](#s2--transfer-characteristic) | I<sub>D</sub>–V<sub>G</sub> at V<sub>DS</sub> = 50 mV and 1.1 V |
| [S3](#s3--output-characteristic) | I<sub>D</sub>–V<sub>D</sub> family and output resistance r<sub>o</sub> |
| [S4](#s4--physics-check) | UA = UB = 0 and VSAT × 100 |
| [S5](#s5--parametric-variation) | 14 single-parameter variations |
| [S6](#s6--approximate-match-with-tcad) | Fitting `nfit` to the TCAD curves |
| [S7](#s7--cmos-inverter) | CMOS inverter V<sub>out</sub> vs V<sub>in</sub> |
| [S8](#s8--repository-contents) | Repository contents and how to run |
| [Conclusions](#conclusions) | Summary of all results |

---

## Set-up and tools

| Tool | Used for |
|---|---|
| LTspice 26.0.2 (Windows) | Circuit simulation with the BSIM4.6.1 engine; `.dc` sweeps, `.step`, `.op` |
| PTM 65 nm card (nominal, low and high copies) | Model parameters; copies edited one parameter at a time |
| Python 3 (NumPy, pandas, Matplotlib) | Reading exported data, extracting V<sub>TH</sub>, SS, DIBL, I<sub>ON</sub>, I<sub>OFF</sub>, g<sub>ds</sub>, plotting |
| Git / GitHub | Version control of scripts, schematics and data |

### Test benches

The n-MOSFET has source and body at ground, with a swept gate source and a fixed drain source (transfer characteristic) or the reverse (output characteristic).

```spice
* Transfer characteristic (S2)          * Output characteristic (S3)
.include ptm65nm.txt                    .include ptm65nm.txt
M1 d g 0 0 nmos L=65n W=1u              M1 d g 0 0 nmos L=65n W=1u
Vd d 0 {VDS}                            Vd d 0 0
Vg g 0 0                                Vg g 0 {VGS}
.dc Vg 0 1.2 10m                        .dc Vd 0 1.2 100m
.step param VDS list 0.05 1.1           .step param VGS list 0.3 0.6 0.9 1.5
```

### Extraction methods used throughout

| Quantity | Definition |
|---|---|
| V<sub>TH,lin</sub> | Gate-voltage intercept of the tangent at the point of maximum transconductance g<sub>m</sub> (V<sub>DS</sub> = 50 mV) |
| V<sub>TH,cc</sub> | V<sub>GS</sub> at which I<sub>D</sub> = 100 nA·W/L = 1.54 µA (constant-current threshold) |
| DIBL | ΔV<sub>TH,cc</sub> / ΔV<sub>DS</sub> between V<sub>DS</sub> = 50 mV and 1.1 V |
| SS | Minimum of dV<sub>GS</sub>/d(log<sub>10</sub> I<sub>D</sub>) in the subthreshold region |
| I<sub>ON</sub>, I<sub>OFF</sub> | I<sub>D</sub> at V<sub>GS</sub> = 1.1 V and at V<sub>GS</sub> = 0 (V<sub>DS</sub> as stated) |
| g<sub>ds</sub>, r<sub>o</sub> | g<sub>ds</sub> = dI<sub>D</sub>/dV<sub>DS</sub> from `numpy.gradient`; r<sub>o</sub> = 1/g<sub>ds</sub>, in kΩ·µm for W = 1 µm |

> The threshold voltage is a *definition*, not a measurement: two methods give different values for the same curve, so the method is always stated.

---

## S1 – Reading the model card

**Question.** For L = 65n and L = 70n, compute Leff and Weff from the card, and Cox from TOXE. Then run `.op` at V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V, note I<sub>d</sub> for both cases and comment on the observed trend.

**Relations used**

```
Leff = L + XL − 2·LINT        Weff = W − 2·WINT        Cox = εox / TOXE
εox = 3.9 ε0 = 3.45 × 10⁻¹¹ F/m
```

Card values: `XL = −30 nm`, `LINT = 5.25 nm`, `WINT = 5 nm`, `TOXE = 1.85 nm`, `VTH0 = 0.423 V`, `RDSW = 165 Ω·µm`.

| Quantity | L = 65 nm | L = 70 nm |
|---|---|---|
| Physical gate length L + XL | 35 nm | 40 nm |
| Effective channel length Leff | 24.5 nm | 29.5 nm |
| Effective width Weff (W = 1 µm) | 0.99 µm | 0.99 µm |
| Oxide capacitance Cox = εox/TOXE | 1.87 µF/cm² (18.7 fF/µm²) | 1.87 µF/cm² (18.7 fF/µm²) |
| Gate–channel capacitance Cox·Weff·Leff | 0.453 fF | 0.545 fF |
| I<sub>d</sub> from `.op` at V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V | 1.222 mA | 1.137 mA |

**Observed trend.** Increasing the drawn length from 65 nm to 70 nm raises Leff from 24.5 nm to 29.5 nm (about +20 %), and the drain current at V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V falls from 1.222 mA to 1.137 mA (about −7 %). The current drops much less than the 20 % increase in Leff would suggest, because the on-current of a short-channel device is limited not only by the channel length but also by the source/drain series resistance (RDSW) and by velocity saturation.

Cox depends only on TOXE, so it is identical for both lengths. The gate capacitance Cox·Weff·Leff grows with Leff, so the longer device has less current and more gate capacitance, i.e. it is slower.

---

## S2 – Transfer characteristic

**Question.** Simulate I<sub>D</sub>–V<sub>G</sub> at V<sub>DS</sub> = 50 mV and 1.1 V (L = 65 nm). Export the data and use Python to plot both on linear and logarithmic axes. Extract V<sub>TH</sub>, I<sub>ON</sub> and I<sub>OFF</sub> and compare them with the table of Section 5.1.

**Method.** The nominal device (L = 65 nm, W = 1 µm, body tied to source) was simulated with V<sub>GS</sub> swept from 0 to 1.2 V in 10 mV steps for V<sub>DS</sub> = 50 mV and 1.1 V. The data sets `s2_50mv_data.csv` and `s2_1_1_data.csv` are processed by `s2pyth.py`.

![I_D–V_G on linear and logarithmic axes](S2.png)
*I<sub>D</sub>–V<sub>GS</sub> of the nominal 65 nm n-MOSFET at V<sub>DS</sub> = 50 mV and 1.1 V, linear (left) and logarithmic (right) axes.*

![V_TH by max-gm extrapolation, I_ON and I_OFF](extracted_parameters_plot.png)
*V<sub>TH,lin</sub> from the tangent at maximum g<sub>m</sub>, with the I<sub>ON</sub> and I<sub>OFF</sub> points marked.*

**Extracted parameters**

| Quantity | Method | V<sub>DS</sub> = 50 mV | V<sub>DS</sub> = 1.1 V | Manual (Sec. 5.1) |
|---|---|---|---|---|
| V<sub>TH,lin</sub> | max-g<sub>m</sub> tangent | 0.376 V | 0.324 V | 0.38 V (50 mV) |
| V<sub>TH,cc</sub> | I<sub>D</sub> = 100 nA·W/L | 0.270 V | 0.133 V | 0.27 V, 0.13 V |
| DIBL | ΔV<sub>TH,cc</sub>/ΔV<sub>DS</sub> | – | 130 mV/V | ≈ 130 mV/V |
| SS | min dV<sub>GS</sub>/dlog I<sub>D</sub> | 89.8 mV/dec | 96.0 mV/dec | 90, 96 mV/dec |
| I<sub>ON</sub> | V<sub>GS</sub> = 1.1 V | 193.9 µA/µm | 1.152 mA/µm | 1.15 mA/µm |
| I<sub>OFF</sub> | V<sub>GS</sub> = 0 | 2.07 nA/µm | 66.9 nA/µm | ≈ 67 nA/µm |
| g<sub>m,max</sub> | `numpy.gradient` | 0.476 mS/µm | 1.516 mS/µm | – |

**Discussion**

- **Agreement with the manual.** Every extracted value lies within a few per cent of the reference table, so the overlay requirement of the manual is met.
- **Threshold depends on the definition.** At V<sub>DS</sub> = 50 mV the tangent method gives V<sub>TH,lin</sub> = 0.376 V and the constant-current method gives V<sub>TH,cc</sub> = 0.270 V for the same curve. The constant-current value is lower because it marks the onset of conduction, whereas the extrapolated value marks the strong-inversion line. The method must be stated and used identically for TCAD and SPICE.
- **DIBL.** Raising V<sub>DS</sub> from 50 mV to 1.1 V shifts V<sub>TH,cc</sub> from 0.270 V to 0.133 V (≈ 130 mV/V). This lowers the source barrier, so I<sub>OFF</sub> rises 32× (2.07 → 66.9 nA/µm) and the subthreshold swing degrades from 89.8 to 96.0 mV/dec.
- **On-current.** I<sub>ON</sub> rises only 5.9× (0.194 → 1.152 mA/µm) for a 22× increase of V<sub>DS</sub>: at 1.1 V the channel is velocity-saturated, so the current is no longer proportional to V<sub>DS</sub>.

**Conclusion.** The nominal PTM 65 nm n-MOSFET has I<sub>ON</sub>/I<sub>OFF</sub> ≈ 1.7 × 10⁷ at V<sub>DS</sub> = 1.1 V, DIBL of 130 mV/V and SS of 90–96 mV/dec; the extraction reproduces the reference table of the manual.

---

## S3 – Output characteristic

**Question.** Produce the I<sub>D</sub>–V<sub>D</sub> family at V<sub>GS</sub> = 0.3, 0.6, 0.9 and 1.5 V. Compute g<sub>ds</sub> with `np.gradient` and report r<sub>o</sub> = 1/g<sub>ds</sub> in saturation at the highest V<sub>GS</sub>, in kΩ·µm.

**Method.** V<sub>D</sub> was swept from 0 to 1.2 V in 0.1 V steps while V<sub>GS</sub> was stepped (`.step param VGS list 0.3 0.6 0.9 1.5`), with L = 65 nm and W = 1 µm. `s3pyth.py` parses the stepped data in `s3_data.csv` block by block, computes g<sub>ds</sub> = dI<sub>D</sub>/dV<sub>DS</sub> with `numpy.gradient` and r<sub>o</sub> = 1/g<sub>ds</sub>. Because W = 1 µm, r<sub>o</sub> in Ω equals r<sub>o</sub> in Ω·µm, and is divided by 1000 for kΩ·µm.

![Output characteristics with g_ds and r_o annotation](output_characteristics_with_ro.png)
*I<sub>D</sub>–V<sub>DS</sub> family of the nominal device with the saturation point at V<sub>GS</sub> = 1.5 V annotated (g<sub>ds</sub> = 0.281 mS/µm, r<sub>o</sub> = 3.56 kΩ·µm).*

| V<sub>GS</sub> (V) | I<sub>D</sub> at 1.0 V (µA/µm) | g<sub>ds</sub> at 1.0 V (mS/µm) | r<sub>o</sub> at 1.0 V (kΩ·µm) | r<sub>o</sub> at 1.2 V (kΩ·µm) |
|---|---|---|---|---|
| 0.3 | 32 | 0.063 | 15.77 | 12.67 |
| 0.6 | 397 | 0.210 | 4.76 | 4.68 |
| 0.9 | 842 | 0.235 | 4.26 | 4.27 |
| 1.5 | 1673 | 0.298 | 3.36 | 3.56 |

**Requested value.** At V<sub>GS</sub> = 1.5 V the end-point derivative at V<sub>DS</sub> = 1.2 V gives g<sub>ds</sub> = 0.281 mS/µm and **r<sub>o</sub> = 3.56 kΩ·µm**. A central difference at V<sub>DS</sub> = 1.0 V gives 3.36 kΩ·µm, in agreement with the 3.4 kΩ·µm quoted in the manual.

**Discussion.** The curves reach saturation already at V<sub>DS</sub> ≈ 0.3–0.5 V, even for V<sub>GS</sub> = 1.5 V, so the current is limited by velocity saturation rather than by pinch-off. In saturation I<sub>D</sub> still rises linearly with V<sub>DS</sub> (finite r<sub>o</sub>) because of channel-length modulation (PCLM) and DIBL. A higher V<sub>GS</sub> gives a larger current, hence a larger g<sub>ds</sub> and a smaller r<sub>o</sub> (3.36 kΩ·µm at 1.5 V against 4.26 kΩ·µm at 0.9 V). At V<sub>GS</sub> = 0.3 V the device is below threshold, so the large r<sub>o</sub> there is not a saturation value.

**Conclusion.** r<sub>o</sub> ≈ 3.6 kΩ·µm (1.2 V end point) or 3.4 kΩ·µm (1.0 V); the intrinsic voltage gain g<sub>m</sub>·r<sub>o</sub> is therefore low (a few tens at most), typical for a short-channel transistor.

---

## S4 – Physics check

**Question.** Re-run S2 once with UA = UB = 0 and once with VSAT multiplied by 100. Overlay the three curves and explain which TCAD model each of these corresponds to (Enormal, HighFieldSaturation).

**Method.** Three transistors with the same geometry (L = 65 nm, W = 1 µm) were placed in one schematic (`s4.asc`) and simulated together: M1 uses the original card (`normal.pm`), M2 the card with UA = UB = 0, and M3 the card with VSAT × 100 (12 434 000 m/s). V<sub>GS</sub> was swept from 0 to 1.2 V at V<sub>DS</sub> = 1.1 V and 50 mV (`s4_1_1_IdVg.csv`, `s4_50mv_IdVg.csv`, plotted by `s4pyth.py`).

![Overlay of original, UA=UB=0 and VSAT x100 curves](S2_IdVg_Comparison.png)
*Overlay of the three cases (log scale, V<sub>DS</sub> = 1.1 V).*

| Case | I<sub>ON</sub> 1.1 V (mA/µm) | I<sub>OFF</sub> 1.1 V (nA/µm) | I<sub>ON</sub> ratio | I<sub>ON</sub> 50 mV (µA/µm) | I<sub>ON</sub> ratio |
|---|---|---|---|---|---|
| Original card | 1.152 | 67.0 | 1.00 | 193.8 | 1.00 |
| UA = UB = 0 | 1.222 | 81.6 | 1.06 | 230.0 | 1.19 |
| VSAT × 100 | 2.675 | 76.2 | 2.32 | 206.7 | 1.07 |

**Mapping to the TCAD mobility models**

| SPICE change | TCAD model | Field responsible | Physical effect |
|---|---|---|---|
| UA = UB = 0 | **Enormal** | Vertical (gate) field | Removes the mobility degradation by surface scattering at the Si/SiO₂ interface |
| VSAT × 100 | **HighFieldSaturation** | Lateral (drain) field | Removes the saturation of the carrier velocity at high E<sub>∥</sub> |

- **UA, UB ↔ Enormal.** In BSIM4 the effective mobility is U0 divided by a factor that grows with the vertical field, (UA + UB·E<sub>eff</sub>)·E<sub>eff</sub>. Setting UA = UB = 0 switches this degradation off, which is the role of the Enormal model in Sentaurus: mobility is then the low-field value U0 at every gate voltage. The curves separate only at large V<sub>GS</sub> (below ≈ 0.3 V they overlap). The effect is largest at V<sub>DS</sub> = 50 mV, where the device is in the linear, mobility-limited region (I<sub>ON</sub> +19 %); at V<sub>DS</sub> = 1.1 V it is only +6 % because velocity saturation limits the current.
- **VSAT ↔ HighFieldSaturation.** Multiplying VSAT by 100 removes the velocity limit, so carriers keep their mobility-limited drift velocity in the high lateral field near the drain, which is what disabling HighFieldSaturation does in TCAD. At V<sub>DS</sub> = 1.1 V the on-current more than doubles (1.152 → 2.675 mA/µm, ×2.32) and the curve no longer bends over at high V<sub>GS</sub>. At V<sub>DS</sub> = 50 mV the lateral field is small, so the effect is only +7 %.
- **Subthreshold region.** Both modifications change I<sub>OFF</sub> only modestly (6.7 × 10⁻⁸ → 8.2 × 10⁻⁸ A/µm for UA = UB = 0 and 7.6 × 10⁻⁸ A/µm for VSAT × 100 at 1.1 V). The extracted V<sub>TH,lin</sub> moves by −9 mV and +79 mV respectively, mainly because the g<sub>m</sub> shape used by the extraction changes, not because the threshold changes.

**Conclusion.** The current of a nanoscale MOSFET is controlled by two different fields. The vertical field (UA, UB; Enormal in TCAD) matters at low V<sub>DS</sub> and high V<sub>GS</sub>; the lateral field (VSAT; HighFieldSaturation in TCAD) dominates at high V<sub>DS</sub>. Both are needed to reproduce I<sub>ON</sub>, and removing velocity saturation changes I<sub>ON</sub> more than removing mobility degradation.

---

## S5 – Parametric variation

**Question.** Simulate I<sub>D</sub>–V<sub>G</sub> at V<sub>DS</sub> = 0.4 V and I<sub>D</sub>–V<sub>D</sub> at V<sub>GS</sub> = 1.1 V for experiments 1 to 14, where one parameter is varied around its nominal value. Plot with legends and explain the trend of each case by device physics (V<sub>TH</sub>, I<sub>ON</sub>, I<sub>OFF</sub>). Where the result does not match the expected physics, explain why, in terms of how SPICE treats that parameter.

**Method.** Three copies of the model card (`low.pm`, `normal.pm`, `high.pm`) were included in one schematic with three transistors M1, M2, M3 (L = 65 nm, W = 1 µm). For every experiment one parameter was edited in the low and high copies and the sweeps were exported (`s5_n_vg.csv` for I<sub>D</sub>–V<sub>GS</sub> at V<sub>DS</sub> = 0.4 V and `s5_n_vd.csv` for I<sub>D</sub>–V<sub>DS</sub> at V<sub>GS</sub> = 1.1 V). `s5pyth_vg.py` extracts V<sub>TH</sub> by a linear fit of I<sub>D</sub>(V<sub>GS</sub>) over the points where g<sub>m</sub> exceeds 90 % of its maximum (V<sub>TH</sub> is the intercept) and SS from a linear fit of log I<sub>D</sub> over the steepest 10 % of the subthreshold slope. I<sub>OFF</sub> is I<sub>D</sub> at V<sub>GS</sub> = 0 (V<sub>DS</sub> = 0.4 V); I<sub>ON</sub> is I<sub>D</sub> at V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V. Each figure shows (a) linear I<sub>D</sub>–V<sub>GS</sub> with the V<sub>TH</sub> construction, (b) log I<sub>D</sub>–V<sub>GS</sub> and (c) I<sub>D</sub>–V<sub>DS</sub>.

| Exp. | Parameter | Low / nominal / high | Role |
|---|---|---|---|
| 1 | VTH0 | 0.30 / 0.423 / 0.55 V | threshold |
| 2 | TOXE | 1.5 / 1.85 / 2.5 nm | oxide |
| 3 | L (drawn) | 55 / 65 / 100 nm | length |
| 4 | XL | −35 / −30 / −15 nm | length offset |
| 5 | LINT | 2 / 5.25 / 8 nm | LDD overlap |
| 6 | W (drawn) | 0.5 / 1 / 2 µm | width |
| 7 | WINT | 0 / 5 / 40 nm | width loss |
| 8 | NDEP | 1.5 / 2.54 / 4 × 10¹⁸ cm⁻³ | channel doping |
| 9 | NSD | 5 × 10¹⁹ / 2 × 10²⁰ / 5 × 10²⁰ cm⁻³ | S/D doping |
| 10 | XJ | 10 / 19.6 / 30 nm | junction depth |
| 11 | NGATE | 1 × 10¹⁹ / 2 × 10²⁰ / 1 × 10²¹ cm⁻³ | poly doping |
| 12 | U0 | 300 / 491 / 700 cm²/V·s | mobility |
| 13 | VSAT | 0.8 / 1.24 / 2 × 10⁷ cm/s | velocity |
| 14 | RDSW | 50 / 165 / 400 Ω·µm | series R |

> **Data note.** In the saved simulations the *High* copy of the card used in experiments 9 to 14 still contained the channel doping NDEP = 4 × 10¹⁸ cm⁻³ of experiment 8. For experiments 10 to 12 the *High* curve is therefore numerically identical to the experiment 8 *High* curve and is **not usable**. For experiments 9, 13 and 14 the *High* curve is interpreted relative to the experiment 8 *High* curve (marked ‡). *Low* and *nominal* curves are unaffected and carry the main conclusions.

### Experiment 1 – VTH0 (0.30 / 0.423 / 0.55 V)

![Experiment 1: VTH0](VTH0.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 0.30 V | 0.280 | 97.9 | 143 | 1.346 |
| Nominal | 0.423 V | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 0.55 V | 0.531 | 92.0 | 0.295 | 0.951 |

**Trend.** Extracted V<sub>TH</sub> follows VTH0 one-for-one (−120 / +131 mV); the whole I<sub>D</sub>–V<sub>GS</sub> curve slides sideways. I<sub>OFF</sub> changes exponentially while SS stays at 92–98 mV/dec; I<sub>ON</sub> changes only +16.8 % / −17.5 %.
**Reason.** Subthreshold current ∝ exp[(V<sub>GS</sub> − V<sub>TH</sub>)/(n·v<sub>T</sub>)], so a 0.12 V shift moves I<sub>OFF</sub> by about one decade, whereas in strong inversion I<sub>D</sub> varies roughly linearly with the overdrive (≈ 0.7 V), so the same shift is a small fraction. Agrees with device physics.

### Experiment 2 – TOXE (1.5 / 1.85 / 2.5 nm)

![Experiment 2: TOXE](TOXE.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 1.5 nm | 0.338 | 90.2 | 21.6 | 1.226 |
| Nominal | 1.85 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 2.5 nm | 0.513 | 102.5 | 1.35 | 0.995 |

**Trend.** The thin oxide (1.5 nm) lowers V<sub>TH</sub> (−62 mV), improves SS and raises I<sub>ON</sub> (+6.4 %) but increases I<sub>OFF</sub> (×3.0); the 2.5 nm oxide does the opposite (V<sub>TH</sub> +113 mV, SS 102.5 mV/dec, I<sub>OFF</sub> ÷5.4, I<sub>ON</sub> −13.6 %).
**Reason.** Cox = εox/TOXE is 23.0 / 18.7 / 13.8 fF/µm², so gate control (n = 1 + C<sub>dep</sub>/Cox) and inversion charge change. *SPICE note:* VTH0 is fixed in the card, yet V<sub>TH</sub> still moves because BSIM4 rescales the depletion term by TOXE/TOXM and TOXM stays 1.85 nm; the direction agrees with V<sub>TH</sub> = V<sub>FB</sub> + 2φ<sub>B</sub> + Q<sub>dep</sub>/Cox.

### Experiment 3 – L drawn (55 / 65 / 100 nm)

![Experiment 3: L drawn](L%28drawn%29.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 55 nm | 0.278 | 96.3 | 143 | 1.635 |
| Nominal | 65 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 100 nm | 0.484 | 93.1 | 1.14 | 0.762 |

**Trend.** A shorter drawn length (Leff = 14.5 nm) gives V<sub>TH</sub> −122 mV, I<sub>OFF</sub> ×19.8, SS 96.3 mV/dec and I<sub>ON</sub> +41.9 %; L = 100 nm (Leff = 59.5 nm) gives V<sub>TH</sub> +84 mV, I<sub>OFF</sub> ÷6.3 and I<sub>ON</sub> −33.9 %.
**Reason.** Classic short-channel behaviour: charge sharing and DIBL (DVT, ETA0) pull V<sub>TH</sub> down and leakage up as Leff shrinks. I<sub>ON</sub> grows only as Leff<sup>−0.47</sup>, not as 1/Leff, because the series resistance RDSW (≈ 167 Ω) and velocity saturation limit the current. Consistent with device physics.

### Experiment 4 – XL (−35 / −30 / −15 nm)

![Experiment 4: XL](XL.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | −35 nm | 0.359 | 94.0 | 19.1 | 1.317 |
| Nominal | −30 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | −15 nm | 0.453 | 92.9 | 2.15 | 0.917 |

**Trend.** XL = −35 nm (Leff = 19.5 nm) gives V<sub>TH</sub> −41 mV, I<sub>OFF</sub> ×2.7 and I<sub>ON</sub> +14.3 %; XL = −15 nm (Leff = 39.5 nm) gives V<sub>TH</sub> +53 mV, I<sub>OFF</sub> ÷3.4 and I<sub>ON</sub> −20.4 %.
**Reason.** In BSIM4 Leff = L + XL − 2·LINT, so XL is only a length offset that models lithography and etch bias. It acts exactly like a change of L (experiment 3) and has no mechanism of its own; the trends are those of short-channel roll-off.

### Experiment 5 – LINT (2 / 5.25 / 8 nm)

![Experiment 5: LINT](LINT.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 2 nm | 0.430 | 92.8 | 3.58 | 1.024 |
| Nominal | 5.25 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 8 nm | 0.353 | 94.2 | 22 | 1.339 |

**Trend.** A larger LINT (8 nm) shortens the channel (Leff = 19 nm): V<sub>TH</sub> −47 mV, I<sub>OFF</sub> ×3.1, I<sub>ON</sub> +16.2 %; a smaller LINT (2 nm, Leff = 31 nm) gives V<sub>TH</sub> +30 mV, I<sub>OFF</sub> ÷2.0, I<sub>ON</sub> −11.1 %.
**Reason.** LINT is the lateral diffusion of the source/drain under each gate edge, so more LINT means a shorter electrical channel and the same trends as a shorter L. *SPICE note:* the series resistance is set separately by RDSW, so a deeper overlap does not add resistance in the model.

### Experiment 6 – W drawn (0.5 / 1 / 2 µm)

![Experiment 6: W drawn](W%28drawn%29.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 0.5 µm | 0.400 | 93.3 | 3.57 | 0.572 |
| Nominal | 1 µm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 2 µm | 0.400 | 93.3 | 14.5 | 2.312 |

**Trend.** V<sub>TH</sub> (0.400 V) and SS (93.3 mV/dec) are identical for all widths, while I<sub>OFF</sub> and I<sub>ON</sub> scale with width (I<sub>ON</sub> ratios 0.50 : 1 : 2.01).
**Reason.** Weff = W − 2·WINT = 0.49 / 0.99 / 1.99 µm and I<sub>D</sub> ∝ Weff. No narrow-width effect appears because the card sets K3 = DVT0W = DVT1W = 0, so all per-micron quantities are independent of width, as in the ideal MOSFET equation.

### Experiment 7 – WINT (0 / 5 / 40 nm)

![Experiment 7: WINT](WINT.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 0 nm | 0.400 | 93.3 | 7.28 | 1.160 |
| Nominal | 5 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 40 nm | 0.401 | 93.3 | 6.69 | 1.098 |

**Trend.** WINT changes only the effective width: Weff = 1.00 / 0.99 / 0.92 µm. I<sub>OFF</sub> follows (×1.01 / ÷1.08), I<sub>ON</sub> changes +0.7 % / −4.7 %, and V<sub>TH</sub> and SS are unchanged.
**Reason.** WINT is the width lost at the isolation edge and enters only through Weff = W − 2·WINT. The −4.7 % in I<sub>ON</sub> is smaller than the −7.1 % in Weff, so the strong-inversion current is not exactly proportional to Weff in the model; the deviation is a few per cent and does not change the conclusion.

### Experiment 8 – NDEP (1.5 / 2.54 / 4 × 10¹⁸ cm⁻³)

![Experiment 8: NDEP](NDEP.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 1.5e18 cm⁻³ | 0.383 | 86.2 | 5.28 | 1.221 |
| Nominal | 2.54e18 cm⁻³ | 0.400 | 93.3 | 7.21 | 1.152 |
| High | 4e18 cm⁻³ | 0.412 | 101.0 | 11.1 | 1.105 |

**Trend.** SS degrades with doping (86.2 / 93.3 / 101.0 mV/dec), I<sub>ON</sub> falls (+5.9 % / −4.1 %), I<sub>OFF</sub> rises with NDEP (÷1.4 / ×1.5) and V<sub>TH</sub> moves by only −17 / +12 mV.
**Reason.** A higher NDEP raises the depletion capacitance (n = 1 + C<sub>dep</sub>/Cox) and impurity scattering, so SS and I<sub>ON</sub> worsen as expected. *SPICE note:* VTH0 is given directly in this card, so NDEP does not raise the threshold as in a real device; the worse SS then increases the current at V<sub>GS</sub> = 0, which is why I<sub>OFF</sub> rises instead of falling. The small V<sub>TH</sub> change comes through the short-channel terms only.

### Experiment 9 – NSD (5 × 10¹⁹ / 2 × 10²⁰ / 5 × 10²⁰ cm⁻³)

![Experiment 9: NSD](NSD.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 5e19 cm⁻³ | 0.400 | 93.3 | 7.14 | 1.152 |
| Nominal | 2e20 cm⁻³ | 0.400 | 93.3 | 7.21 | 1.152 |
| High ‡ | 5e20 cm⁻³ | 0.412 | 101.0 | 11.1 | 1.106 |

**Trend.** No measurable effect: for NSD = 5 × 10¹⁹ cm⁻³, I<sub>OFF</sub> ÷1.01, I<sub>ON</sub> −0.1 %, V<sub>TH</sub> and SS unchanged; the *High* curve differs from the experiment 8 *High* curve by less than 0.4 %.
**Reason.** Physically a heavier source/drain should lower the series resistance and change the junction profile, but BSIM4 takes the series resistance from RDSW and uses NSD only in the logarithmic built-in potential and in junction models, so the DC characteristics are almost independent of NSD. This is a case where SPICE does not reproduce process intuition.

### Experiment 10 – XJ (10 / 19.6 / 30 nm)

![Experiment 10: XJ](XJ.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 10 nm | 0.402 | 93.3 | 6.94 | 1.137 |
| Nominal | 19.6 nm | 0.400 | 93.3 | 7.21 | 1.152 |
| High (not usable) | 30 nm | – | – | – | – |

**Trend.** Halving XJ to 10 nm changes V<sub>TH</sub> by +2 mV, I<sub>OFF</sub> by ÷1.04 and I<sub>ON</sub> by −1.3 % only.
**Reason.** A shallower junction should improve short-channel control (less lateral spread, lower DIBL) but increase the S/D sheet resistance. In this card the resistance is the fixed RDSW and XJ enters only secondary short-channel and junction terms, so the response is weak and neither physical effect is captured.

### Experiment 11 – NGATE (10¹⁹ / 2 × 10²⁰ / 10²¹ cm⁻³)

![Experiment 11: NGATE](NGATE.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 1e19 cm⁻³ | 0.397 | 93.3 | 7.13 | 1.116 |
| Nominal | 2e20 cm⁻³ | 0.400 | 93.3 | 7.21 | 1.152 |
| High (not usable) | 1e21 cm⁻³ | – | – | – | – |

**Trend.** Lowering NGATE to 10¹⁹ cm⁻³ reduces I<sub>ON</sub> by 3.1 % while V<sub>TH</sub> (−2 mV) and I<sub>OFF</sub> (÷1.01) hardly change.
**Reason.** A lightly doped poly gate depletes at the oxide interface, adding a series capacitance, i.e. a thicker effective oxide, which reduces the inversion charge only at large V<sub>GS</sub>. In subthreshold the poly is not depleted, so I<sub>OFF</sub> and SS are unaffected. Agrees with device physics.

### Experiment 12 – U0 (300 / 491 / 700 cm²/V·s)

![Experiment 12: U0](U0.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 300 cm²/V·s | 0.421 | 93.3 | 4.75 | 1.069 |
| Nominal | 491 cm²/V·s | 0.400 | 93.3 | 7.21 | 1.152 |
| High (not usable) | 700 cm²/V·s | – | – | – | – |

**Trend.** U0 = 300 cm²/V·s (−39 %) lowers I<sub>OFF</sub> by ÷1.5 but I<sub>ON</sub> by only 7.3 %; the extracted V<sub>TH</sub> shifts by +21 mV and SS is unchanged.
**Reason.** Subthreshold current is proportional to mobility (I<sub>OFF</sub> ratio 0.66 against 0.61 for U0). In strong inversion the current is limited by velocity saturation (experiment 13) and by RDSW (experiment 14), so I<sub>ON</sub> depends weakly on U0. U0 does not change VTH0; the V<sub>TH</sub> shift is an extraction effect because the lower g<sub>m</sub> moves the extrapolated intercept.

### Experiment 13 – VSAT (0.8 / 1.24 / 2 × 10⁷ cm/s)

![Experiment 13: VSAT](VSAT.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 0.8e7 cm/s | 0.391 | 93.4 | 6.42 | 0.892 |
| Nominal | 1.24e7 cm/s | 0.400 | 93.3 | 7.21 | 1.152 |
| High ‡ | 2e7 cm/s | 0.420 | 101.3 | 12 | 1.396 |

**Trend.** I<sub>ON</sub> changes −22.6 % for VSAT = 0.8 × 10⁷ cm/s and +26.3 % for 2 × 10⁷ cm/s (‡ relative to the experiment 8 *High* curve); I<sub>OFF</sub> and SS are essentially unchanged and the I–V curves saturate earlier for low VSAT.
**Reason.** In a short channel the carriers reach v<sub>sat</sub> early, so I<sub>D</sub> ≈ W·Cox·(V<sub>GS</sub> − V<sub>TH</sub>)·v<sub>sat</sub>. I<sub>ON</sub> changes less than VSAT itself (−35 % / +61 %) because RDSW and partial saturation share the voltage drop. VSAT acts only at high lateral field, hence no subthreshold effect.

### Experiment 14 – RDSW (50 / 165 / 400 Ω·µm)

![Experiment 14: RDSW](RDSW.png)

| Case | Value | V<sub>TH</sub> (V) | SS (mV/dec) | I<sub>OFF</sub> (nA/µm) | I<sub>ON</sub> (mA/µm) |
|---|---|---|---|---|---|
| Low | 50 Ω·µm | 0.424 | 93.3 | 7.1 | 1.559 |
| Nominal | 165 Ω·µm | 0.400 | 93.3 | 7.21 | 1.152 |
| High ‡ | 400 Ω·µm | 0.391 | 101.2 | 11.2 | 0.765 |

**Trend.** I<sub>ON</sub> rises +35.3 % for RDSW = 50 Ω·µm and falls −30.8 % for 400 Ω·µm (‡ relative to the experiment 8 *High* curve); I<sub>OFF</sub> and SS do not change; the extracted V<sub>TH</sub> shifts by +24 / −21 mV.
**Reason.** RDSW/Weff ≈ 167 Ω at the nominal value is about two thirds of the on-resistance at low V<sub>DS</sub>, so it limits I<sub>ON</sub> directly. At the tiny subthreshold current the IR drop is negligible, so I<sub>OFF</sub> and SS are unaffected. The V<sub>TH</sub> shift is an extraction artefact: R<sub>ds</sub> degenerates g<sub>m</sub> and moves the extrapolated intercept.

### Summary of the parametric study

Change of the extracted quantities for the low and high value, relative to the nominal device (V<sub>DS</sub> = 0.4 V for V<sub>TH</sub> and I<sub>OFF</sub>; V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V for I<sub>ON</sub>). "n/a" marks cases that could not be evaluated (see the data note); ‡ marks values relative to the experiment 8 *High* curve.

| # | Parameter | ΔV<sub>TH</sub> (low / high) | I<sub>OFF</sub> (low / high) | ΔI<sub>ON</sub> (low / high) | Dominant mechanism |
|---|---|---|---|---|---|
| 1 | VTH0 | −120 mV / +131 mV | ×19.83 / ÷24.39 | +16.8 % / −17.5 % | threshold shift |
| 2 | TOXE | −62 mV / +113 mV | ×3.00 / ÷5.35 | +6.4 % / −13.6 % | Cox, gate control |
| 3 | L (drawn) | −122 mV / +84 mV | ×19.77 / ÷6.31 | +41.9 % / −33.9 % | short-channel roll-off |
| 4 | XL | −41 mV / +53 mV | ×2.66 / ÷3.35 | +14.3 % / −20.4 % | length offset |
| 5 | LINT | +30 mV / −47 mV | ÷2.01 / ×3.05 | −11.1 % / +16.2 % | LDD overlap, Leff |
| 6 | W (drawn) | 0 / 0 mV | ÷2.02 / ×2.01 | −50.3 % / +100.7 % | Weff scaling |
| 7 | WINT | 0 / +1 mV | ×1.01 / ÷1.08 | +0.7 % / −4.7 % | Weff offset |
| 8 | NDEP | −17 mV / +12 mV | ÷1.36 / ×1.53 | +5.9 % / −4.1 % | depletion capacitance |
| 9 | NSD | 0 / 0 mV ‡ | ÷1.01 / ×1.00 ‡ | −0.1 % / +0.0 % ‡ | negligible in DC |
| 10 | XJ | +2 mV / n/a | ÷1.04 / n/a | −1.3 % / n/a | weak, secondary terms |
| 11 | NGATE | −2 mV / n/a | ÷1.01 / n/a | −3.1 % / n/a | poly depletion |
| 12 | U0 | +21 mV / n/a | ÷1.52 / n/a | −7.3 % / n/a | mobility (weak on I<sub>ON</sub>) |
| 13 | VSAT | −8 mV / +8 mV ‡ | ÷1.12 / ×1.08 ‡ | −22.6 % / +26.3 % ‡ | velocity saturation |
| 14 | RDSW | +24 mV / −21 mV ‡ | ÷1.02 / ×1.01 ‡ | +35.3 % / −30.8 % ‡ | series resistance |

**Overall findings**

- **Most influential parameters.** I<sub>OFF</sub> is controlled mainly by the threshold-related quantities: VTH0 (×20 / ÷24), the length parameters L, XL and LINT (×2–20) and TOXE (×3 / ÷5). I<sub>ON</sub> is controlled by the width (±100 %), the length (±14–42 %) and by the parasitic and velocity-limit parameters RDSW (+35 / −31 %) and VSAT (−23 / +26 %).
- **Weak or absent influence.** NSD, XJ, WINT and NGATE change the DC characteristics by only a few per cent, and the width W changes no per-micron quantity. U0 changes I<sub>OFF</sub> almost linearly but I<sub>ON</sub> very little, because strong-inversion current in a 25 nm channel is limited by velocity saturation and series resistance.
- **Where SPICE departs from process intuition.** (i) NDEP does not shift V<sub>TH</sub> because VTH0 is explicit; it changes SS, so I<sub>OFF</sub> rises with doping. (ii) TOXE shifts V<sub>TH</sub> through the TOXE/TOXM rescaling. (iii) NSD and XJ act only through secondary terms, since the S/D resistance is a separate parameter (RDSW). (iv) V<sub>TH</sub> shifts seen for U0 and RDSW are extraction artefacts caused by a changed g<sub>m</sub>, not changes of the threshold.

**Conclusion.** The compact model reproduces the expected physical trends for the parameters that appear explicitly in its equations (VTH0, TOXE, Leff-related, W, VSAT, RDSW), while parameters that describe the process (NSD, XJ, NDEP) influence the I–V curves only through a few secondary terms.

---

## S6 – Approximate match with TCAD

**Question.** Following Module 6 of the handout and from your own understanding, tune `nfit` to match the TCAD curves: I<sub>D</sub>–V<sub>G</sub> at V<sub>DS</sub> = 0.4 V and I<sub>D</sub>–V<sub>D</sub> at V<sub>GS</sub> = 0.9 V, both on linear axes, as much as possible. Deliver overlays of TCAD and SPICE and a table of the parameters changed, with the PTM value and the value used.

**Files.** The tuned card is `nfit.pm` (a renamed copy of the PTM card, so the original card is untouched), the schematic is `Draft5.asc`, the TCAD exports are `q5.csv` (I<sub>D</sub>–V<sub>G</sub>, V<sub>D</sub> = 0.05 V and 0.4 V) and `q6.csv` (I<sub>D</sub>–V<sub>D</sub>, V<sub>GS</sub> = 0.3, 0.6, 0.9, 1.5 V), and the SPICE export is `idvg.txt`. The plotting scripts are `s6pyth_vg.py` and `s2pyth_vd.py`.

**Parameters changed in `nfit`**

| Parameter | PTM value | Value used | Purpose |
|---|---|---|---|
| VTH0 | 0.423 | 0.685 | Shifts the I<sub>D</sub>–V<sub>G</sub> curve to the right, towards the TCAD threshold |
| VOFF | −0.13 | −0.6 | Corrects the low-current (subthreshold) offset behaviour |
| NFACTOR | 1.9 | 5 | Subthreshold slope: improves subthreshold matching and reduces threshold-shift mismatch |
| U0 | 0.0491 | 0.02 | Lowers the linear/saturation-region current |
| VSAT | 124340 | 84340 | Lowers the saturation current ION |
| PCLM | 0.04 | 1.1 | Channel-length modulation: slope of I<sub>D</sub>–V<sub>D</sub> in saturation |
| ETA0 | 0.0058 | 0.0088 | DIBL: refines the output characteristics |

Following Module 6, Step 0 first makes the card describe the TCAD device (physical gate 40 nm → `L = 70n`, `W = 1u`, 5 nm gate oxide, no tunnelling, body tied to source), and the knobs are then turned in the order VTH0 → NFACTOR/VOFF → ETA0 → U0/VSAT/PCLM.

**Observations.** The tuned card brings the SPICE curves close to the TCAD curves in the linear region and in the saturation slope. A perfect match is not possible: a compact model captures the physics where it can and fits where it must, and it does not capture all of the detail that TCAD resolves (doping-profile variations, surface non-uniformities, traps and charge). It does not replace TCAD; it captures enough detail to build circuits around a standard fabrication process.

---

## S7 – CMOS inverter

**Question.** Simulate the CMOS inverter with L = 65 nm for both devices, W = 1 µm (nMOS) and 2 µm (pMOS), V<sub>DD</sub> = 1.1 V (all other parameters default). Obtain the V<sub>out</sub> versus V<sub>in</sub> plot (V<sub>in</sub> from 0 to V<sub>DD</sub>) and explain why this is called a CMOS "inverter".

**Set-up.** The pMOS (M4, top) and nMOS (M3, bottom) share the gate (V<sub>in</sub>) and the drain (V<sub>out</sub>); the pMOS source is at V<sub>DD</sub> and the nMOS source is at ground, with the bodies tied to their sources. The simulation is a DC sweep of V<sub>in</sub> (`.dc V2 0 1.1 0.005`, 221 points) on the netlist generated from `s7.asc`. Because only L, W and V<sub>DD</sub> were specified, the transistors use LTspice's built-in **level-1** MOSFET models (LTspice notes that 65 nm is shorter than recommended for level 1). Data: `s7_data.csv`; plotted by `s7pyth.py`.

| Parameter | nMOS (M3) | pMOS (M4) |
|---|---|---|
| L | 65 nm | 65 nm |
| W | 1 µm | 2 µm |
| V<sub>DD</sub> | 1.1 V | 1.1 V |
| Models | LTspice default (level 1) | LTspice default (level 1) |

![CMOS inverter transfer curve](s7_CmosInverter.png)
*V<sub>out</sub> versus V<sub>in</sub> of the CMOS inverter.*

**Extracted inverter parameters**

| Quantity | Definition | Value |
|---|---|---|
| V<sub>OH</sub> | V<sub>out</sub> at V<sub>in</sub> = 0 | 1.10 V |
| V<sub>OL</sub> | V<sub>out</sub> at V<sub>in</sub> = V<sub>DD</sub> | 5.2 nV ≈ 0 V |
| V<sub>M</sub> | V<sub>in</sub> at which V<sub>out</sub> = V<sub>in</sub> | 0.643 V |
| Peak gain | min dV<sub>out</sub>/dV<sub>in</sub> | −20.5 (at V<sub>in</sub> = 0.645 V) |
| V<sub>IL</sub>, V<sub>IH</sub> | points where the slope is −1 | 0.540 V, 0.805 V |
| NM<sub>L</sub> = V<sub>IL</sub> − V<sub>OL</sub> | low noise margin | 0.54 V |
| NM<sub>H</sub> = V<sub>OH</sub> − V<sub>IH</sub> | high noise margin | 0.30 V |

**Why it is called an inverter**

- **Logic inversion.** For V<sub>in</sub> = 0 V the nMOS is off and the pMOS is on, connecting the output to V<sub>DD</sub> (V<sub>out</sub> = 1.10 V). For V<sub>in</sub> = 1.1 V the pMOS is off and the nMOS is on and pulls the output to ground (V<sub>out</sub> ≈ 0 V). A low input produces a high output and a high input produces a low output, which is the logical NOT function.
- **Regenerative transition.** Around V<sub>M</sub> the curve drops almost vertically: both transistors conduct and the gain reaches about −21. Since |gain| > 1 between V<sub>IL</sub> = 0.54 V and V<sub>IH</sub> = 0.81 V, small deviations of the input are amplified and pushed to the rails, restoring the logic levels stage after stage. The peak value is limited by the 5 mV sweep step.
- **Switching threshold.** The pMOS is twice as wide as the nMOS to compensate for its lower mobility, but with identical default transconductance parameters it becomes the stronger device, so the inverter switches above V<sub>DD</sub>/2: V<sub>M</sub> = 0.643 V. For two square-law transistors with zero threshold voltage, V<sub>M</sub> = V<sub>DD</sub>/(1 + √(β<sub>n</sub>/β<sub>p</sub>)) = 1.1/(1 + √0.5) = 0.644 V, which matches the simulated 0.643 V. As a result the noise margins are asymmetric (0.54 V and 0.30 V).
- **Static power.** In each stable state one of the two series transistors is off, so there is no DC path from V<sub>DD</sub> to ground and the static power is essentially zero; current flows only during switching. This complementary action of a p-type and an n-type device is what "CMOS" stands for.

**Conclusion.** The circuit produces the logical complement of its input with full rail-to-rail output levels, a switching threshold of 0.64 V and a peak gain of about −21, and it dissipates negligible static power, which explains why the CMOS inverter is the basic building block of digital logic. A simulation with the PTM 65 nm model card would give a smaller noise-margin asymmetry; the qualitative explanation is unchanged.

---

## S8 – Repository contents

All Python code used in the experiments is in this repository, to be used during the end-semester viva.

| Exercise | Schematic / model cards | Python script | Data and figures |
|---|---|---|---|
| S1 | `s1/` (`65nm_MOSFET_Char1.asc`, `65nm_MOSFET_Char2.asc`, logs) | – (hand calculation) | `.op` results in the logs |
| S2 | LTspice schematic with `.step` on V<sub>DS</sub> | `s2pyth.py` | `s2_50mv_data.csv`, `s2_1_1_data.csv`, `S2.png`, `extracted_parameters_plot.png`, `transfer_characteristics*.png` |
| S3 | LTspice schematic with `.step` on V<sub>GS</sub> | `s3pyth.py` | `s3_data.csv`, `output_characteristics_with_ro.png`, `output_characteristics*.png`, `s3.png` |
| S4 | `s4.asc`, `low.pm`, `normal.pm`, `high.pm` | `s4pyth.py` | `s4_1_1_IdVg.csv`, `s4_50mv_IdVg.csv`, `S2_IdVg_Comparison.png`, `s4.png` |
| S5 | `s5.asc`, `s5_idVd.asc`, `low.pm`, `normal.pm`, `high.pm` | `s5pyth_vg.py` | `s5_1_vg.csv` … `s5_14_vd.csv`, one PNG per parameter (`VTH0.png` … `RDSW.png`) |
| S6 | `nfit.pm`, `Draft5.asc` | `s6pyth_vg.py`, `s2pyth_vd.py` | `q5.csv`, `q6.csv`, `idvg.txt` |
| S7 | `s7.asc` | `s7pyth.py` | `s7_data.csv`, `s7_CmosInverter.png` |

The repository also contains earlier drafts and raw LTspice files (`.raw`, `.log`, `.net`, `Draft*.asc`) that are not needed to reproduce the results.

### How to reproduce

1. Install LTspice and the PTM 65 nm model card (`ptm65nm.txt`), and place it next to the schematic (the `.include` path is relative to the schematic's folder).
2. Open the schematic of the exercise and run it (**Simulate → Run**).
3. In the plot window choose **File → Export data as text** to produce the `.csv` / `.txt` file.
4. Run the matching script from the repository folder, for example:

```bash
pip install numpy pandas matplotlib
python s2pyth.py     # S2: transfer characteristic and V_TH / SS / DIBL extraction
python s3pyth.py     # S3: output characteristic and r_o
python s4pyth.py     # S4: physics check overlay
python s5pyth_vg.py  # S5: all 14 parametric experiments (one PNG per parameter)
python s7pyth.py     # S7: CMOS inverter
```

---

## Conclusions

| Exercise | Result |
|---|---|
| **S1** | Leff = 24.5 nm (L = 65 nm) and 29.5 nm (L = 70 nm), Weff = 0.99 µm, Cox = 1.87 µF/cm². I<sub>D</sub> at V<sub>GS</sub> = V<sub>DS</sub> = 1.1 V is 1.222 mA vs 1.137 mA: only about 7 % lower for a 20 % longer channel, because series resistance and velocity saturation weaken the length dependence. |
| **S2** | I<sub>ON</sub> = 1.15 mA/µm, I<sub>OFF</sub> = 66.9 nA/µm, V<sub>TH,lin</sub> = 0.376 V, V<sub>TH,cc</sub> = 0.270 / 0.133 V, DIBL = 130 mV/V and SS = 90 / 96 mV/dec, all consistent with the manual. The threshold depends on its definition. |
| **S3** | The output characteristic saturates early (V<sub>DS</sub> ≈ 0.3–0.5 V) by velocity saturation; r<sub>o</sub> = 3.56 kΩ·µm (1.2 V) and 3.36 kΩ·µm (1.0 V) at V<sub>GS</sub> = 1.5 V. |
| **S4** | UA = UB = 0 (Enormal in TCAD) raises I<sub>ON</sub> by 19 % at V<sub>DS</sub> = 50 mV but only 6 % at 1.1 V; VSAT × 100 (HighFieldSaturation) raises I<sub>ON</sub> by 2.3× at 1.1 V but only 7 % at 50 mV. |
| **S5** | Of the 14 parameters, VTH0, TOXE and the length parameters control I<sub>OFF</sub> and V<sub>TH</sub>; W, L, RDSW and VSAT control I<sub>ON</sub>; NSD, XJ, WINT and NGATE have little DC effect. SPICE departs from process intuition for NDEP, TOXE, NSD and XJ because VTH0 and RDSW are explicit parameters. |
| **S6** | The card `nfit` was tuned (VTH0, VOFF, NFACTOR, U0, VSAT, PCLM, ETA0) to approach the TCAD curves; a compact model fits where it must and cannot replicate every TCAD detail. |
| **S7** | The CMOS inverter gives rail-to-rail inversion with V<sub>M</sub> = 0.643 V, peak gain about −21 and noise margins of 0.54 V (low) and 0.30 V (high), with no static current path. |
| **S8** | Scripts, data and schematics are archived in this repository. |

**Closing remark.** A compact model captures terminal behaviour in milliseconds and, with a handful of tuned parameters, reproduces the main features of the device (threshold, subthreshold slope, DIBL, velocity-saturated current, output resistance). It does not replace TCAD, which resolves the internal physics and is the better choice when the smallest possible deviation is needed, but for general circuit simulation LTspice is an excellent tool and is sufficient to build circuits such as the inverter around a fixed process.

---

*Report by M Sahith (Sahith Mantripragada), 25EC01021 · IIT Bhubaneswar · EC2L104 – Introduction to EDA Tools*