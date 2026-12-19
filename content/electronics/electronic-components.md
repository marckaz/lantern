---
title: Common Electronic Components
kind: article
grade: A
tags: components, resistor, capacitor, diode, led, transistor, mosfet, ic, regulator, electronics
summary: Resistors limit current, capacitors store charge and smooth voltage, diodes let current flow one way, transistors switch and amplify, and integrated circuits pack whole circuits into one chip.
sources:
  - Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd edition (2015)
  - All About Circuits, Volume III: Semiconductors (open textbook)
  - Manufacturer datasheets (e.g. 1N4007, 2N2222, IRLZ44N, LM7805, AMS1117)
---
## Passive components

| Part | Symbol letter | What it does | Key ratings |
|---|---|---|---|
| Resistor | R | Limits current, divides voltage | Ohms, power (¼ W common), tolerance |
| Capacitor | C | Stores charge; smooths supplies; blocks DC and passes AC | Farads, **voltage rating**, type |
| Inductor | L | Stores energy in a magnetic field; filters; used in switching regulators | Henries, current rating |
| Potentiometer | RV | Adjustable resistor or voltage divider (a knob) | Ohms, linear or log |

**Capacitor types:** ceramic (small values, no polarity, 100 nF "decoupling" caps next to every chip); electrolytic (large values, **polarised**: the stripe marks the negative leg, and reversing it can make it burst). Use a voltage rating comfortably above the circuit voltage.

## Semiconductors

**Diode (D):** current flows from anode to cathode only. The band marks the **cathode**. Silicon diodes drop about 0.6 to 0.7 V. Uses: reverse-polarity protection, rectifying AC, and a "flyback" diode across relay and motor coils to absorb voltage spikes.

**LED:** a diode that emits light. **Always** needs a current-limiting resistor: see [[led-resistor]]. The longer leg is the anode (+); the flat side of the rim marks the cathode (−).

**Zener diode:** conducts backwards at a set voltage; used as a simple voltage reference.

**Bipolar transistor (Q), e.g. 2N2222 (NPN):** a small base current controls a larger collector current. As a switch: emitter to ground, load between supply and collector, and a base resistor (often 1 kΩ) from a logic pin.

**MOSFET (Q), e.g. logic-level N-channel:** voltage at the gate switches a large current with almost no gate current. Good for motors and LED strips. Choose a "logic-level" part that fully turns on at your logic voltage (3.3 V or 5 V), and add a 10 kΩ resistor from gate to source so it stays off when undriven.

## Integrated circuits (U)

- **Voltage regulators**: linear (e.g. 7805 for 5 V, AMS1117-3.3 for 3.3 V) are simple but waste the excess voltage as heat; switching (buck) converters are efficient.
- **Op-amps**: amplify and compare signals.
- **Microcontrollers**: small programmable computers. See [[microcontrollers-intro]].
- **Timers** (555), logic gates, sensors, motor drivers.

Pin 1 is marked by a dot or notch. Always check the **datasheet** for pinout and limits.

## Other parts you will meet

Switches and buttons (S, SW), relays (K), connectors (J), fuses (F), crystals (Y), and transformers (T).

See [[reading-schematics]] for the symbols and [[resistor-color-code]] for reading resistor values.
