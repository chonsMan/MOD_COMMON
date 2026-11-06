---
type: test
sources:
  - MOD_PSSE/06_MARKDOWN/completed/Calculator.md
  - MOD_COMMON/mod_runner/calculator.py
updated: 2026-11-06
tags: [test, tool, mod]
---
# Calculator

Toolbar window for plant-controller parameters ([[mod_runner.gui.calculator]], math in [[mod_runner.calculator]];
shared with PSLF; not in a build without MOD, [[packaging]]). From the IBR Test Tool's formulas:
AVR voltage droop band, PFR frequency droop band, plant Q limits, Kc, ddn / dup, AVR test state conditions (from
the Volt Step Up / Down play-ins), tie-line impedance, reference voltage, state estimation operating points. Uses the
controller MVA base `PpcInfo.mva` ([[ppc-families]]). Design and worked example: [[source-calculator]].
