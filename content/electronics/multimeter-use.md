---
title: Using a Multimeter
kind: article
grade: A
tags: multimeter, measurement, voltage, current, continuity, resistance, testing, troubleshooting
summary: Measure voltage in parallel (probes across the part), current in series (break the circuit and pass the current through the meter), and resistance and continuity only with the power off.
caution: Only measure mains voltage with a meter rated CAT II or higher for that voltage, with undamaged leads, and with training. Measuring current with the leads in voltage mode, or voltage with the leads in the current jack, can blow the meter's fuse or the meter.
sources:
  - Fluke, ABCs of Multimeter Safety and multimeter application guides
  - IEC 61010-1, measurement categories (CAT I to CAT IV)
  - SparkFun, How to Use a Multimeter (CC BY-SA tutorial)
---
## The jacks

- **COM**: the black lead, always.
- **V Ω**: the red lead for voltage, resistance, continuity and diode tests.
- **mA / µA** and **10 A**: the red lead only when measuring current. Move it back afterwards.

## Voltage (DC or AC)

1. Select **V⎓** (DC) or **V~** (AC). On manual-range meters, pick a range above the expected value.
2. Touch the probes **across** the part or supply: red to the higher point, black to the lower or ground.
3. A minus sign means the probes are reversed: no harm done.

Use it to check batteries (a "12 V" lead-acid battery reads about 12.6 V full and 12.0 V when about half discharged), supplies and the voltage at each point in a circuit.

## Current

1. Move the red lead to the **mA** or **10 A** jack. Start with 10 A if you do not know the current.
2. **Break the circuit** and connect the meter so the current flows **through** it (in series).
3. Never put the meter across a battery or supply in current mode: it is a near short circuit and will blow the fuse.

## Resistance

Turn the power **off** and, ideally, lift one leg of the part out of circuit: other parts in parallel change the reading. Select **Ω** and touch the probes across it. Do not hold both probe tips with your fingers, as your body resistance adds a parallel path for high values.

## Continuity

Select the continuity mode (the speaker or sound symbol). It beeps when the probes are connected through a low resistance. Use it, power off, to find broken wires, check fuses and switches, and test PCB traces for open circuits and solder bridges.

## Diode test

Red probe to the anode, black to the cathode: a silicon diode shows about 0.5 to 0.7 V and an LED may glow faintly. Reversed, it should show "OL" (open).

## Troubleshooting a dead circuit

1. Check the supply voltage at the source, then at the board's input.
2. Work forward along the circuit, measuring each point to ground, until the voltage is not what it should be: the fault is between the last good point and the first bad one. This is the same divide-and-conquer approach as the [[debugging-method]].
3. With power off, check continuity of suspected connections and fuses.

See [[electrical-safety]] and [[soldering-basics]].
