# L07: A 1-phase fault that was really a 3-phase fault

PSS®E 36.6, MOD_PSSE MQT build (SRP 4_17 L-G fault), 2026-11-03. Plants: Swift Air (`01_CLIENTS\Origis\Swift Air`),
Scatter Wash, Mammoth Solar.

## 1. Symptom

The IBR Test Tool's SRP "1-phase (L-G) fault" (`4_17_SRP_1PH_FAULT`) gave a POC voltage of 0 during the fault: the
same trace, sample for sample, as the bolted 3-phase fault.

## 2. Diagnosis

1. Read the call: `dist_bus_fault_3(1, 0, [1, 1, bus, 0, 1], [0, -2E11, 0, 0, 0, 0])`: UNITS 1 (admittance in MVA),
   unbalanced type 1 (L-G), VALUES 1–2 = 0 / −2E11 (PSS®E's bolted default).
2. Read its API doc (`psspy.dist_bus_fault_3.__doc__`). VALUES 1–2 are "the fault admittance or impedance to be used in
   the simulation"; VALUES 3–6, and the unbalanced type, are used "if phase voltages are to be calculated". So the
   simulation applies VALUES 1–2 as a shunt at the bus, balanced, like any positive-sequence fault.
3. Ran a 1 s → 1.1 s fault at the POM bus three ways on Scatter Wash and Swift Air: `dist_3phase_bus_fault` bolted,
   the IBR `dist_bus_fault_3` call, and `dist_scmu_fault_3` (L-G). **Verified**: the first two give the same POC V,
   P and Q (V = 0).
4. `dist_scmu_fault_3` ("calculate an unbalanced fault and apply the equivalent positive sequence fault admittance")
   failed on Scatter Wash with ierr 4, "Data Requirements not met": the SAV has no sequence data. On Swift Air, whose
   SAV has it, it ran: POC V1 = 0.83 p.u. during a bolted L-G fault.
5. Checked every SAV on the machine with `seqd_2([0, 1])` (ierr 4 = no sequence data): 15 of about 840 have it
   (Swift Air and Wing Solar and their copies). No `.seq` files anywhere.

## 3. Root cause

A positive-sequence simulation can only show an unbalanced fault as the equivalent positive-sequence shunt:
Y_f = 1 / (Z2 + Z0 + 3 Zf) for L-G, where Z2 and Z0 are the negative and zero sequence Thevenin impedances at the bus.
Working that out needs the sequence network. `dist_bus_fault_3` doesn't: it takes the shunt as given, so with the
bolted default it is a bolted 3-phase fault whatever the unbalanced type says. `dist_scmu_fault_3` computes Y_f
from the case's sequence data (an SCMU calculation), so it needs that data.

## 4. Fix procedure

- Apply L-G faults with `dist_scmu_fault_3([0, 1, 1, bus, 0, 1], [Rf, Xf, 0, 0])` (Rf / Xf in p.u. on the system
  base; 0 / 0 = bolted). Engineer's choice, 2026-11-03.
- Before the run, check the case has sequence data (`seqd_2` ierr 0) and stop with a clear message when it doesn't.
  Faking Z2 / Z0 (e.g. Z2 = Z1) would give a number that looks like an answer.
- Sequence data comes from the plant's `.seq` file (`resq`), added to a copy of the SAV.

## 5. Worked example

Swift Air, bolted fault at bus 101 (POM 101 → 100), 10 s → 10.2 s, MQT step `04_4_17_1ph_fault`:

| Fault | POC V during (p.u.) | POC P / Q during | After |
|---|---|---|---|
| 3-phase bolted (`4_9`) | 0 | 0 / 0 | 146.5 MW, 1.029 p.u. |
| IBR `dist_bus_fault_3` L-G | 0 | 0 / 0 | same as 3-phase |
| `dist_scmu_fault_3` L-G | 0.83 | −2940 MW / −20,300 MVAr | 146.6 MW, 1.029 p.u. |

The large P / Q is the grid's positive-sequence fault infeed through the POM branch into bus 101; with a 3-phase
bolted fault V = 0 hides it (S = V · I*).

## 6. Checklist

- An "L-G" result whose POC voltage goes to 0 is a 3-phase fault. A bolted L-G at a strong bus leaves V1 well
  above 0 (about 2/3 when Z0 ≈ Z1).
- Does the SAV have sequence data? `seqd_2([0, 1])` ierr 0 = yes, 4 = no.
- Use `dist_scmu_fault_3` for unbalanced faults, `dist_3phase_bus_fault` for balanced ones.
- P / Q on a branch at the faulted bus include the grid's fault infeed; read the plant's units for its own response.

## 7. Open questions

- PSLF: how its 1-phase fault is applied (`MOD_PSLF`) and whether it needs sequence data the same way. Not checked.
