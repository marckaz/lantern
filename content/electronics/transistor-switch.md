---
title: Switching Loads With Transistors and MOSFETs
kind: article
grade: A
tags: transistor, mosfet, switch, npn, base resistor, flyback diode, relay, motor, microcontroller
summary: A microcontroller pin can only supply a few milliamps. To switch a motor, relay or LED strip, put an NPN transistor or a logic-level N-channel MOSFET between the load and ground, drive it from the pin through a resistor, and add a flyback diode across any coil.
caution: Keep mains voltages out of hobby circuits. Use a relay module with proper isolation and enclosure, or have mains switching done by a qualified person.
sources:
  - Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd edition (2015), chapters 2 and 3
  - Manufacturer datasheets (2N2222A, BC337, IRLZ44N, AO3400)
  - All About Circuits, Volume III: Semiconductors (open textbook)
---
## The low-side switch

The load sits between the positive supply and the transistor. The transistor connects the load to ground when turned on.

```
+V ── load ──┐
             C (or D)
   pin ─R─ B (or G)   transistor
             E (or S)
             │
GND ─────────┴── (shared with the microcontroller ground)
```

The microcontroller and the load supply **must share ground**.

## NPN bipolar transistor (e.g. 2N2222, BC337)

Good for loads up to a few hundred milliamps.

1. Find the load current **I_c** (for example a 100 mA relay coil).
2. Check the transistor's minimum gain **hFE** in its datasheet (say 100). The base needs at least I_c ÷ hFE = 1 mA. Drive it **5 to 10 times harder** so the transistor saturates fully (switches hard on): about 5 to 10 mA.
3. Base resistor: **R_b = (V_pin − 0.7 V) ÷ I_b**.
   - 5 V pin, 5 mA: (5 − 0.7) ÷ 0.005 ≈ 860 Ω → use **820 Ω or 1 kΩ**.
   - 3.3 V pin, 5 mA: (3.3 − 0.7) ÷ 0.005 = 520 Ω → use **470 Ω**.
4. Check the pin can supply that current ([[microcontrollers-intro]]).
5. A saturated transistor drops about 0.2 V. Heat in it is roughly 0.2 V × I_c.

## N-channel MOSFET (e.g. IRLZ44N, AO3400)

Better for higher currents (amps) because it wastes very little power when fully on.

- Choose a **logic-level** MOSFET whose datasheet gives a low R_DS(on) at your gate voltage (3.3 V or 5 V). Many common MOSFETs (such as the IRFZ44N without the L) need 10 V to turn fully on and will overheat on 3.3 V.
- Add a **100 Ω resistor** between the pin and the gate to limit switching current spikes.
- Add a **10 kΩ pull-down** from gate to source so the load stays off while the microcontroller boots.
- Heat: P = I² × R_DS(on). At 3 A with 0.03 Ω, that is 0.27 W, which is fine without a heatsink. At 10 A it is 3 W, which needs one.

## Flyback diode: always for coils

Relays, motors and solenoids produce a large voltage spike when switched off, which can destroy the transistor. Put a diode (1N4007 or 1N4148 for small relays; a fast or Schottky diode for motors) **across the load**, with its **cathode (stripe) to +V**. It does nothing in normal operation and absorbs the spike at switch-off.

## Checking it works

- With the pin HIGH, measure collector-to-emitter (or drain-to-source) voltage: it should be near 0 V (fully on).
- If it is several volts, the transistor is not saturated: lower the base resistor or use a logic-level MOSFET.
- If the transistor is hot, check the current and voltage drop.

See [[electronic-components]], [[ohms-law-power]] and [[breadboard-prototyping]].
