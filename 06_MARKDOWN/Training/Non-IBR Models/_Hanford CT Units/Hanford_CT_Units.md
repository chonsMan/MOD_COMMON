# Hanford CT Units: how a gas-turbine generator's dynamic models work together

Hanford CTG1 and CTG2 (GWF Energy), PSLF. Taught 2026-10-28.

**Case.** `MOD_PSLF\02_WRK_DIR\01_MODELS\GWFPWR_1_UNITS_DYD.dyd` with `GWFPWR_1_UNITS_SAV.sav` / `_EPC.epc`.
**Manual.** `MOD_PSLF\05_DOCS\PSLF Dynamic Models\PSLF Dynamics Data_part 1.pdf` and `_part 2.pdf`.

**How to read this lesson.**

- Section 1 introduces the plant and the case.
- Section 2 gives the big picture: which model does what and which signals connect them.
- Section 3 takes one model at a time. Each part starts with the general description of the model (also kept on its
    own in `..\<model>\<model>.md`), then shows what the Hanford data means, with numbers and a simulation.
- Section 4 puts it back together: four events, and what every model does during each one.
- Section 5 lists what to question in this case, and Section 6 is the checklist for the next plant.

**Verified** = checked against a PSLF run or the manual. **Estimate** = reasoned, not yet checked by a run.

The relay models in the DYD (lhvrt, lhfrt) are not covered.

## 1. The plant and the case

| Item | Value |
|---|---|
| Units | CTG1 (bus 34431 GWF_HEP1) and CTG2 (bus 34433 GWF_HEP2), 13.8 kV, id "1". Same models and data. |
| Connection | 3-winding GSU to the 115 kV bus 34429 GWF_HEP, with a 13.8 kV tertiary bus 365549 GWFHEPINT. |
| Dispatch (EPC) | pgen = pmax = 55.3 MW each, qmax 41 / qmin −18.5 MVAr, mbase 71.18 MVA. |
| Initial conditions (PSLF report) | P 55.30 MW, Q 9.80 MVAr, Vt 1.0348 p.u., It 0.7625 p.u., Efd 2.382 p.u., rotor angle 104.0°. |
| Models per unit | genqec (generator), esac7c (exciter), pss2c (stabilizer), oel2c (OEL), uel2c (UEL), ggov3 (governor). |
| Time step | Δt = 1/240 s (4·Δt = 0.0167 s). |

**Two things PSLF does to this case before it runs.** Both are verified in the PSLF report.

1. **It nets the 115 kV equivalent into a load.** The 115 kV equivalent machine `EQ` at bus 34429 has no dynamic
    model, so PSLF nets it ("Total generation netted: −99.4 MW"). In the dynamic run, the two CTGs then form an
    island feeding that netted load.
    - Any change in output becomes a change in frequency. A Pref step on CTG1 in the case as delivered sent its
     speed to 1.049 p.u. and left it at 1.015.
    - For the event runs in this lesson, a stiff source was added in a scratch copy: a `gencls` on `EQ`, 100,000 MVA,
     H = 100, L''d = 0.1. The test runner's playback does the same kind of thing with a slack gencls.
2. **It changes five time constants per unit.** "Fix bad data" raises any time constant shorter than 4·Δt:

    | Model | Parameter | DYD | Used |
    |---|---|---|---|
    | pss2c | T2, T4 | 0.010 | 0.0167 |
    | ggov3 | ta | 0.010 | 0.0167 |
    | ggov3 | tb | 0.000 | 0.0167 |
    | oel2c | TAoel | 0.010 | 0.0167 |

    Only the pss2c change matters; see [pss2c at Hanford](#pss2c-at-hanford).

## 2. The big picture

![How the six models connect](figures/models_signal_flow.png)

*Figure 1. Signal flow between the models of one unit.*

There are **two control loops around one machine**:

- **The voltage loop.** **esac7c** reads the generator's compensated voltage (Vcomp) and field current and sets the
    field voltage Efd. **genqec** turns Efd into flux, and so into terminal voltage and reactive power.
- **The power/speed loop.** **ggov3** reads speed and electrical power and sets the mechanical power Pmech.
    **genqec**'s rotor turns the difference between Pmech and Pe into speed and angle.

Three more models feed the voltage loop:

- **pss2c** reads the *speed* loop (speed and Pe) and acts through the *voltage* loop. It adds a small signal at the
    AVR's summing junction that makes the field produce damping torque.
- **oel2c** and **uel2c** are *takeover* limiters. While the unit is inside its limits their outputs are zero. When
    a limit is reached, they add a signal at the same summing junction (all three flags = 1 here). That signal
    overrides the AVR until the unit is back inside the limit.

The loops act at very different speeds, which is why one model can be studied mostly on its own:

| What | Time scale at Hanford |
|---|---|
| Sub-transient fluxes (genqec T''do, T''qo) | 0.05 s |
| AVR and exciter (esac7c Tr, Te) | 0.02–1.2 s |
| Rotor swings against the grid (local mode) | 2.9 Hz, i.e. a 0.35 s period |
| Governor valve and turbine (ggov3 Tact, ropen) | 1–3 s |
| Load (temperature) limiter (ggov3 Tsa/Tsb, Tfload) | 5–10 s |
| OEL thermal timer (oel2c TFCL / VINVmax) | 19.5 s or longer |
| Supervisory load controller (ggov3 1/Kimw) | about 8,300 s |

## 3. The models, one at a time

The models are taken in the order the signal flows: the generator first (genqec), then the excitation system that
drives it (esac7c) and the three models that feed the exciter (pss2c, oel2c, uel2c), then the governor (ggov3).
Each part has the general description first, then "at Hanford".

<!-- include: ../genqec/genqec.md -->
*General description: [genqec](../genqec/genqec.md).*

### genqec at Hanford

| Group | Hanford data |
|---|---|
| Base, inertia | mva 71.18 MVA. **H = 1.6 s** (114 MW·s stored), D = 0. |
| Reactances (p.u.) | Ld 2.35, Lq 2.15, L'd 0.245, L'q 0.35, L''d = L''q 0.181, Ll 0.13 |
| Time constants (s) | T'do 9.67, T''do 0.05, T'qo 2.95, T''qo 0.05 |
| Saturation | S1 0.125, S12 0.499, satflg 1 (scaled quadratic) |
| Stator, compensation | Ra 0.0045. **xcomp −0.05** (reactive droop). Rcomp 0, Kw 0. |

- **A round-rotor machine.** L'q (0.35) is well below Lq (2.15), and T'qo is a real 2.95 s.
- **Low inertia.** H = 1.6 s is light, typical of a small or aeroderivative unit. That makes the rotor swing
    quickly: the local mode against the stiff grid is **2.9 Hz** (verified, fault run).
- **Saturation starts at a flux of 0.83 p.u.** (A = 0.832, B = 4.42). At rated flux Sa = 0.125: the magnetizing
    paths need about 12 % more current than a linear machine would.
- **xcomp = −0.05 is a 5 % reactive droop.** The AVR holds a point inside the machine, so Vt falls as Q rises. At t = 0,
    Vref = 1.0421 while Vt = 1.0348 (verified).

![genqec saturation](figures/genqec_saturation.png)

*Figure 2. genqec saturation factor for the Hanford data (scaled quadratic, from the manual's formula).*

<!-- include: ../esac7c/esac7c.md -->
*General description: [esac7c](../esac7c/esac7c.md).*

### esac7c at Hanford

| Group | Hanford data |
|---|---|
| Sensing | Tr 0.017 s |
| Voltage PID | Kpr 40, Kir 5.6, Kdr 0. Vrmax / Vrmin 66.3 / −59.4. |
| Field-current regulator | Kpa 56, Kia 0. Vamax / Vamin 66.3 / −59.4. Kf2 0.07 (exciter field current feedback), Kf3 0.007 / Tf 0.5 s (rate), Kf1 0. |
| Power source | **SW1 = 0: PMG / constant source**, Kp 1, Kc1 0, Vbmax 1.2, SW2 1 → **Vp = 1.0** (verified) |
| Exciter | Ke 1, Te 1.2 s, **Kc 0.67**, Kd 1.99, **Vfemax 40**, Vemin 0, E1 6.9 / S 0.2, E2 9.2 / S 2.11 |
| Flags | PSS_flag 1, OEL_flag 1, UEL_flag 1, SCL_flag 0 (no stator current limiter) |

**Initial values check by hand** (verified against the flat run):

| Quantity | Run | Hand check |
|---|---|---|
| Ifd, Efd | 2.382, 2.382 | from genqec |
| Vfe | 8.051 | |
| Ve | (not recorded) | Vfe − Kd · Ifd = 8.051 − 1.99 × 2.382 = **3.311** (Se = 0: Ve is far below E1) |
| In | | Kc · Ifd / Ve = 0.67 × 2.382 / 3.311 = 0.482 |
| Fex | | √(0.75 − 0.482²) = 0.7195 |
| Efd | **2.382** | Ve · Fex = 3.311 × 0.7195 = **2.382** |
| Va | 8.051 | Kpa · (Vc − Kf2 · Vfe) = 56 × (0.7074 − 0.07 × 8.051) = **8.051** |

- **The rectifier costs a lot of voltage.** Kc = 0.67 is a heavy commutation load: the rectifier passes only 72 % of
    Ve to the field.
- **A PMG supply.** The ceiling (Va up to 66.3 with Vp = 1) does not drop when the terminal voltage drops in a fault.
- **Vemin = 0.** The exciter cannot drive the field negative. In the fault run Efd sits at 0 on each down-swing.

**Vref step +0.10 p.u.** (Figure 3, verified):

- Va jumps to its 66.3 limit (full forcing), and Efd peaks at **6.03 p.u.** within 0.1 s.
- Q rises from 9.8 to **43.1 MVAr**.
- Vt settles at **1.1144**, not at the new Vref of 1.1421. This is the xcomp droop: Vt + 0.05 · Q / Vt ≈ 1.1144 + 0.05 × 0.606 / 1.114 = 1.141.

![esac7c Vref step](figures/esac7c_vref_step.png)

*Figure 3. CTG1 exciter Vref +0.10 p.u. at 2 s (stiff grid).*

<!-- include: ../pss2c/pss2c.md -->
*General description: [pss2c](../pss2c/pss2c.md).*

### pss2c at Hanford

| Group | Hanford data |
|---|---|
| Inputs | J1 = 1 (speed), J2 = 3 (electrical power), local (K1 = K2 = 0). Input limits ±2. |
| Washouts | Tw1 = Tw2 = Tw3 = 4 s, Tw4 = 0 (bypassed) |
| Power integration | T6 0, **T7 4 s, Ks2 1.25**, Ks3 1 |
| Ramp tracking | T8 0.5, T9 0.1, n 1, m 5 |
| Gain, phase | **Ks1 5**. T1 / T2 = 0.15 / 0.01, T3 / T4 = 0.15 / 0.01, T10 / T11 = 0.5 / 1.2, T12 / T13 = 1 / 1 (cancel). |
| Output | Vstmax / Vstmin ±0.05. PPSSon 0.25, PPSSoff 0.20, TPgfilt 0.017 s. |

- **Ks2 = T7 / 2H = 4 / (2 × 1.6) = 1.25.** It is set exactly by the standard rule (verified against the data).
- **PSLF reduces the phase lead.** At the 2.88 Hz local mode, the lead-lags give **115°** as entered. PSLF raises
    T2 and T4 to 0.0167 s, which gives **102°**: 13° less lead than the data intends.
- **On/off thresholds.** PPSSon 0.25 and PPSSoff 0.20 are 17.8 and 14.2 MW if the base is the machine MVA
    (estimate: the manual says only "p.u."). At 55.3 MW the PSS is on.

**Fault with and without the PSS** (Figure 4, verified):

- The case: a 3-phase fault at the 115 kV bus from 2.0 to 2.1 s, against the stiff grid.
- **Damping ratio ζ = 0.121 with the PSS, 0.079 without** (fit to the speed peaks). After 5 s, the swing in P is
    0.16 MW peak to peak with the PSS and 3.2 MW without it.
- The output sits on its **±0.05 limits** for the first 1.4 s, so the PSS does less in the first swings than its
    gain suggests.
- **It switches off three times**: 2.03–2.10 s, 2.30–2.42 s and 2.70–2.75 s. Each time Pe fell below PPSSoff
    (3 MW during the fault, −29 MW and 6 MW in the troughs of the swing), and the output logic forced Vst to zero
    until Pe recovered.

![pss2c fault comparison](figures/pss2c_fault_compare.png)

*Figure 4. CTG1 speed after the 115 kV fault, with the PSS on (as modeled) and off (esac7c PSS_flag = 0). Lower
panel: the PSS output.*

<!-- include: ../oel2c/oel2c.md -->
*General description: [oel2c](../oel2c/oel2c.md).*

### oel2c at Hanford

| Group | Hanford data |
|---|---|
| Input | **flag1 = 2: exciter field current Vfe.** **KSCALE 0.081**, so rated Vfe = 1 / 0.081 = **12.35**. TRoel 0.02 s, Kact 1. |
| Levels (p.u. of rated) | **ITFpu 1.2, Ilim 1.2, Iinst 2.65** |
| Levels in Vfe | timer pickup and thermal limit at **Vfe = 14.8**; instantaneous limit at **Vfe = 32.7** (below the exciter's own Vfemax of 40) |
| Timer | K2 1, c2 2, K1 0. VINVmax 2, VINVmin −2. Fixedru 0, Fixedrd 0. **TFCL 39**, Tmax 39.2, Tmin 0, KFB 0. |
| Reference | Krd −99, Kru 99 (fast), KZRU 1, sw1 0 (fixed ramp rates) |
| Activation, regulator | Ireset 99, Ten 0.02 s, Toff 0, ITHoff 0.9. KPoel 0.001, KIoel 0.5. Voel limits 0 / −0.5. Lead-lags off. |

- **At t = 0 the limiter is inactive** (verified): Ipu = 0.081 × 8.051 = **0.652** (65 % of rated), Iref = Iinst
    = 2.65, and Ierr = 99 + 2.65 − 0.652 = **101.0**.
- **The inverse-time curve** (Figure 5): t = 39 / min((Ipu / 1.2)² − 1, 2).
    - Ipu 1.5 → 69 s
    - Ipu 1.8 → 31 s
    - The shortest time is **19.5 s**, reached for Ipu ≥ 2.08.

**Vref +0.30 p.u. for 150 s** (Figure 6, verified). This needed a scratch DYD with the relay models removed, so the
unit wouldn't trip on high voltage first.

| Time | What happened |
|---|---|
| 2.10 s | Ipu passed 1.2, and the thermal timer started. |
| 2.5 s | Ipu reached Iinst; the **instantaneous limit** held it near 2.65 (with some chatter). |
| **21.63 s** | The timer ran out (predicted 2.10 + 19.5 = 21.6 s). Iref ramped down to Ilim = 1.2. |
| after | Vfe held at **14.815** (= 1.2 / 0.081), Efd 4.37, Q **69.5 MVAr**, Vt 1.171. |

- **The thermal limit allows 88.9 MVA, 125 % of the 71.18 MVA base,** because there is no stator current limiter
    (SCL_flag 0). Whether that matches the real field rating is a question for the owner (Section 5).
- **In the fault run, Ipu peaked at 1.69 for about 0.15 s.** The timer barely moved (about 0.15 s of its 39), so the
    OEL did nothing (Figure 9).

![oel2c inverse-time curve](figures/oel2c_inverse_time.png)

*Figure 5. Time from timer pickup to the thermal limit, from the Hanford data.*

![oel2c Vref step](figures/oel2c_vref_up.png)

*Figure 6. CTG1 Vref +0.30 p.u.: the instantaneous limit, then the thermal limit after 19.5 s.*

<!-- include: ../uel2c/uel2c.md -->
*General description: [uel2c](../uel2c/uel2c.md).*

### uel2c at Hanford

| Group | Hanford data |
|---|---|
| Filters | Tup = Tuq = Tuv = 0.02 s, Tqref 0 |
| Voltage scaling | Vbias 1.0, **k1 = k2 = 2** |
| Limit curve | n = 3: (0, −0.27), (0.6, −0.27), (1.08, −0.27). **A flat line at Q = −0.27 p.u.** |
| Regulator | Kul 0.1, Kui 1.0, Vuimax 0.25, Vuimin 0. Kfix 1 (SW1 0). |
| Output | Tu1–Tu4 = 1 (they cancel), limits 0..0.25 |
| Other | xq 1.0 (not used, since SW1 = 0). Kuf 1. |

- **The limit is −0.27 · Vt² × 71.18 = −19.22 · Vt² MVAr.** With Vbias = 1, u = Vt at any voltage, and the flat table
    makes P irrelevant.
- **At t = 0 the base is the machine MVA** (verified): Qref = −0.27 × 1.0348² = **−0.2891**, and
    Vuerr = −0.2891 − 9.80 / 71.18 = **−0.4268**, both exactly as in the run.
- **Compared with the EPC:** the UEL allows −20.6 MVAr at Vt = 1.035, more than the EPC's Qmin of −18.5. The two
    cross at Vt = 0.981.

**Vref −0.10 p.u.** (Figure 7, verified):

- Q fell from 9.8 MVAr, crossed the limit at about 4 s and reached −21.1 MVAr at 4.4 s. Then Vuel (peak 0.024)
    pulled it back.
- It settled **on the limit, −17.66 MVAr at Vt = 0.9585**: −19.22 × 0.9585² = −17.66.

![uel2c Vref step down](figures/uel2c_vref_down.png)

*Figure 7. CTG1 Vref −0.10 p.u.: Q is held on the UEL limit, which itself moves with Vt².*

<!-- include: ../ggov3/ggov3.md -->
*General description: [ggov3](../ggov3/ggov3.md).*

### ggov3 at Hanford

| Group | Hanford data |
|---|---|
| Base | **mwcap 50 MW** |
| Droop | r 0.05, rselect 1 (electrical power), Tpelec 1 s. **16.7 MW/Hz.** Deadband db 0.00014 p.u. = 8.4 mHz. maxerr ±0.05. |
| Speed governor | Kpgov 5, Kigov 1, Kdgov 0 |
| Valve, turbine | **vmax 1.0**, vmin 0.15, Tact 1 s, ropen / rclose ±0.1 p.u./s. **Kturb 2.3, wfnl 0.28**. Flag 0, Dm 0, Teng 0. Tb = Tc = 0. Tbd = Tcd = 1 (cancel). |
| Load limiter | **Ldref 1.4**, Tfload 3 s, Kpload 2, Kiload 0.67, Tsa / Tsb 4 / 5 s, rup / rdown ±99 |
| Acceleration limiter | aset 999 (off), Ka 10, Ta 0.01 s |
| Load controller | **Kimw 0.00012** (on, reset time about 8,300 s), Pmwset set to the initial Pe |
| Filters, test signal | off (ffa = ffb = ffc = 0, dnrate 999, t1–t5 = 0) |

**Maximum output:**

| Limit | Formula | p.u. | MW |
|---|---|---|---|
| Valve wide open | 2.3 · (1.0 − 0.28) | 1.656 | 82.8 |
| Load limiter | tlim = 1.4 / 2.3 + 0.28 = 0.889; 2.3 · (0.889 − 0.28) = Ldref | 1.40 | **70.0** |

**Initial values** (verified):

- **fsr = 0.7625** = 55.49 / 50 / 2.3 + 0.28. Pmech is 55.49 MW, the 55.30 MW output plus 0.19 MW of stator loss.
- fsrt = 1.0: the load limiter sits at its upper limit.
- **Pref = 1.0553** = 1 + 0.05 × 55.3 / 50 (a speed reference, not MW).

**Pref step +0.6 p.u.** (Figure 8, verified, stiff grid). This is far more than the unit can give, so it drives it to its limits.

| Time | What happened |
|---|---|
| 2.0 s | fsrn jumped to 1.0; the valve opened at its 0.1 p.u./s rate limit. |
| 5.45 s | **Pmech peaked at 81.1 MW**, close to the 82.8 MW valve limit. |
| from about 5 s | fsrt came down and took control. |
| after 14.8 s | Within ±0.1 MW of **70.0 MW**, with fsr = 0.8887 = tlim. |

- **Correction to the first ggov3 note** (L04, earlier on 2026-10-28). It estimated the overshoot above 70 MW
    would be small. It is not: the load limiter measures through 4 s / 5 s and 3 s lags, so a fast request overshoots to about
    81 MW for several seconds.
- **mwcap (50 MW) is below the unit's pmax (55.3 MW).** The unit starts at 1.106 p.u. of its own base. It still
    initializes (fuel flow 0.76 < 1), but mwcap is normally the turbine rating, with the limit set by Ldref.

![ggov3 Pref step](figures/ggov3_pref_step.png)

*Figure 8. CTG1 governor Pref +0.6 p.u. at 2 s: the valve overshoots to 81 MW, then the load limiter holds 70 MW.*

## 4. How the models work together

### 4.1 Initialization: the load flow sets everything

PSLF starts from the solved load flow and works backward through the models, so every reference is *computed*, not
entered:

1. **genqec** takes P, Q and Vt from the load flow and finds the rotor angle (104°), Efd (2.382) and Ifd (2.382).
2. **esac7c** takes that Efd and Ifd and finds Ve, Vfe, Va and Vc, then **Vref** (1.0421).
3. **ggov3** takes Pe and finds Pmech (55.49 MW), fsr (0.7625) and **Pref** (1.0553). It also sets Pmwset.
4. **oel2c, uel2c and pss2c** find their states. Both limiters are inactive (Ierr = +101, Vuerr = −0.43), and the
    PSS output is 0.

That is why the flat run stays flat (verified: no change in 20 s). It is also why a bad load flow point, such as Q
outside the UEL or fuel flow above 1, shows up as an initialization warning rather than as a wrong answer.

### 4.2 Four events

| Event | genqec | esac7c | pss2c | oel2c | uel2c | ggov3 |
|---|---|---|---|---|---|---|
| **Vref +0.10** (Fig. 3) | Q 9.8 → 43 MVAr | Va to 66.3, Efd 6.0 → 3.4 | small (±0.01) | Ipu 0.65 → 0.93 (no action) | moves away from its limit | barely moves (P is set by the governor) |
| **Vref +0.30** (Fig. 6) | Q to 117, then 69.5 MVAr | forcing, then follows Voel | small | **instantaneous limit, then thermal limit at 21.6 s** | none | none |
| **Vref −0.10** (Fig. 7) | Q to −21, then −17.7 MVAr | Efd down to 0, then held up by Vuel | small | none | **takes over at −17.7 MVAr** | none |
| **Pref +0.6** (Fig. 8) | P 55 → 81 → 70 MW | holds V; Q 9.8 → 11 MVAr | ±0.01 | none | none | **valve, then load limiter at 70 MW** |
| **115 kV fault** (Fig. 9) | Vt 0.46, P 3 → 147 → −29 MW, 2.9 Hz swing | full forcing both ways, Efd 0 → 7.0 | on its limits, off when Pe < PPSSoff | Ipu 1.69 briefly (no action) | none | fsr 0.68–0.86; Pmech within ±0.7 MW |

The fault shows the division of labor most clearly:

- **The first swing is the generator's and the exciter's alone.** The governor is far too slow: Pmech moved by
    0.7 MW while Pe swung by 175 MW.
- **Damping comes from the damper windings and the PSS.**
- **The limiters act only when the overload lasts.** The OEL saw 1.69 p.u. for 0.15 s and ignored it, as designed.

![All models through the fault](figures/fault_all_models.png)

*Figure 9. CTG1 through the 115 kV fault (2.0–2.1 s): terminal voltage, field voltage, electrical and mechanical
power, and the OEL input.*

### 4.3 The limits on one picture

![P-Q envelope](figures/pq_operating_envelope.png)

*Figure 10. CTG1's limits in the P–Q plane, from the models and the EPC.*

- **P is limited by ggov3:** 70 MW steady, about 81 MW transient.
- **Q is limited by uel2c below, and by oel2c above.**
    - uel2c: −19.2 · Vt² MVAr.
    - oel2c: about 69.5 MVAr at 55 MW in the +0.30 run.
- **Nothing limits the stator current.** The MVA circle is only a reference: there is no SCL (SCL_flag 0), so the
    model can run outside it, as the OEL point shows.
- **The EPC's Qmax / Qmin (41 / −18.5 MVAr) apply only to the load flow.** The dynamic models are not held to them.

## 5. What to question in this case

These are not errors, but each is worth confirming with the owner or the source data:

1. **The case is an island in dynamics.** The `EQ` machine at 34429 has no dynamic model, so it is netted. Any
    study that needs a grid (Vref / Pref steps, faults, playback) must add one, as the test runner does.
2. **mwcap 50 MW is below the EPC pmax of 55.3 MW.** Check the turbine rating (ISO vs. site) and whether Ldref was
    meant to carry the ambient adjustment.
3. **The OEL thermal limit allows 88.9 MVA (125 % of 71.18 MVA), and there is no SCL.** Check KSCALE (rated Vfe =
    12.35) against the exciter's rated field current.
4. **The UEL allows more absorption than the EPC Qmin** above Vt = 0.981 (−20.6 vs. −18.5 MVAr at 1.035).
5. **PSLF raised pss2c T2 / T4 from 0.010 to 0.0167 s**, losing 13° of lead at the local mode. Either enter
    values ≥ 4·Δt that keep the intended phase, or run at a smaller Δt.
6. **The ggov3 overshoot to about 81 MW** on a large request. Check that this is realistic for the turbine's
    temperature control.
7. Minor: uel2c xq = 1.0 differs from genqec Lq = 2.15 (unused while SW1 = 0). uel2c Kuf = 1 has no effect at t = 0
    (Vuerr = Qref − Q exactly); its dynamic effect was not separated out.

## 6. Checklist for the next synchronous unit

1. Read every model's **base** (genqec mva, ggov3 mwcap, the UEL / OEL rated values) and compare with the EPC.
2. Run a **flat run** and check each model's initial values against its static equations (Sections 3 and 4.1).
3. Read the PSLF report for **"set to" messages** (fix bad data) and judge each one.
4. Check whether the case has a **grid source in dynamics**. Look for "Total generation netted".
5. Work out each **limit** by hand (ggov3 load and valve limits, OEL levels and inverse time, UEL curve in MVAr) and
    draw the P–Q picture.
6. Run one event per loop: **Vref step** (AVR), **Pref step** (governor), **fault** (all, plus PSS damping), and
    long steps to reach the **OEL / UEL**.

## Appendix: how the runs were made

All runs were in a scratch folder, on copies of the SAV and DYD, with PSLF started headless:
`C:\Users\JESSEH~1\AppData\Local\Temp\claude\C--Users-JesseHarris-PycharmProjects\200725bd-bb3e-4df6-8246-1e25957ebd55\scratchpad\hanford\run_hanford.py`.
Events were applied to CTG1 at 2.0 s.

| Run | Change | Length | DYD |
|---|---|---|---|
| flat | none | 20 s | as delivered (island), and with the stiff source |
| pref | Pref 1.0553 → 1.6553 | 60 s | + stiff source |
| vref_up | Vref 1.0421 → 1.1421 | 60 s | + stiff source |
| vref_dn | Vref 1.0421 → 0.9421 | 30 s | + stiff source |
| fault | 3-phase fault at 34429, 2.0–2.1 s | 10 s | + stiff source |
| fault_nopss | as fault, esac7c PSS_flag 0 (both units) | 10 s | + stiff source |
| oel | Vref 1.0421 → 1.3421 | 150 s | + stiff source, relay models removed |

The stiff source is `gencls 34429 "GWF_HEP" 115.00 "EQ" : #9 mva=100000 h 100 d 0 ra 0 lppd 0.1`. Figures were
made by `figures.py` in the same folder from the runs' channel files.
