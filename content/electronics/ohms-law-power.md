---
title: Ohm's Law, Power and Basic Circuits
kind: article
grade: A
tags: electronics, ohms law, voltage, current, resistance, power, series, parallel, circuits
summary: Voltage = current × resistance (V = I × R) and power = voltage × current (P = V × I). Resistors in series add up; in parallel, the total is smaller than the smallest one.
sources:
  - Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd edition (2015), chapter 1
  - All About Circuits, Volume I: DC (open textbook, allaboutcircuits.com)
  - OpenStax, University Physics Volume 2, chapters on current and circuits (CC BY)
---
## The three quantities

| Quantity | Symbol | Unit | Water analogy |
|---|---|---|---|
| Voltage | V (or U) | volt (V) | Pressure pushing the water |
| Current | I | ampere (A) | How much water flows per second |
| Resistance | R | ohm (Ω) | How narrow the pipe is |

A circuit needs a **closed loop** from the source, through the load, and back. Current flows the same through every part of a single loop.

## Ohm's law

**V = I × R**, which rearranges to **I = V ÷ R** and **R = V ÷ I**.

Example: a 9 V battery across a 1,000 Ω (1 kΩ) resistor gives I = 9 ÷ 1,000 = **0.009 A = 9 mA**.

## Power

**P = V × I**, and by substituting Ohm's law: **P = I² × R = V² ÷ R**. Power becomes heat in a resistor.

Example: that 1 kΩ resistor on 9 V dissipates 9² ÷ 1,000 = **0.081 W**. A standard ¼ W (0.25 W) resistor is fine. Choose a resistor rated at least **twice** the power it will dissipate.

## Series and parallel

**Series** (one after another): R_total = R1 + R2 + R3. Current is the same through each; voltages add up to the supply.

**Parallel** (side by side): 1 ÷ R_total = 1 ÷ R1 + 1 ÷ R2 + …. For two resistors: R_total = (R1 × R2) ÷ (R1 + R2). Voltage is the same across each; currents add up.

## Voltage divider

Two resistors in series split a voltage:

**V_out = V_in × R2 ÷ (R1 + R2)**

With 5 V in, R1 = 10 kΩ and R2 = 10 kΩ, V_out = 2.5 V. Dividers are used to read sensors and scale voltages down for a microcontroller input, but cannot power a load: drawing current from V_out changes the voltage.

## Kirchhoff's laws

- **Current law:** current into any junction equals current out.
- **Voltage law:** voltages around any closed loop add up to zero (the drops equal the supply).

## Units and prefixes

| Prefix | Symbol | Factor | Example |
|---|---|---|---|
| mega | M | 1,000,000 | 1 MΩ |
| kilo | k | 1,000 | 4.7 kΩ (often written 4k7) |
| milli | m | 0.001 | 20 mA |
| micro | µ (or u) | 0.000001 | 100 µF |
| nano | n | 10⁻⁹ | 100 nF |
| pico | p | 10⁻¹² | 22 pF |

See [[led-resistor]] for a worked example, and [[solar-power-basics]] for power and energy in batteries.
