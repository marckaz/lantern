---
title: Reading Schematics
kind: article
grade: A
tags: schematics, circuit diagram, symbols, electronics, reference designators, nets
summary: A schematic shows how parts connect, not where they sit. Lines are wires, a dot means a junction, labels with the same name are connected, and each part has a reference such as R1 or U2.
sources:
  - IEEE Std 315 / ANSI Y32.2, Graphic Symbols for Electrical and Electronics Diagrams
  - IEC 60617, Graphical symbols for diagrams
  - KiCad documentation, Schematic Editor (docs.kicad.org)
---
## Conventions

- **Lines are connections** (wires, or traces on a board). Their length and position mean nothing physically.
- **A dot** where lines meet means they are joined. Lines that cross **without** a dot are not connected.
- **Net labels:** two wires with the same label (for example `SDA` or `VBAT`) are connected, even if no line joins them.
- **Power symbols:** an up arrow or bar labelled `+5V`, `3V3` or `VCC` is a supply rail; the ground symbol (descending lines or a triangle) is the shared 0 V return. All grounds with the same symbol are connected.
- **Signal flow** is usually drawn left to right, with higher voltages at the top.

## Reference designators

| Letter | Part | | Letter | Part |
|---|---|---|---|---|
| R | Resistor | | Q | Transistor |
| C | Capacitor | | U / IC | Integrated circuit |
| L | Inductor | | J / P | Connector |
| D | Diode / LED | | SW / S | Switch |
| F | Fuse | | K | Relay |
| Y / X | Crystal | | TP | Test point |

The value (10k, 100n, 1N4148) is printed next to the designator. A **bill of materials** (BOM) lists every designator with its part number.

## Common symbols

- **Resistor:** a zig-zag (US style) or a rectangle (IEC style).
- **Capacitor:** two parallel lines; one curved or marked **+** for polarised types.
- **Diode:** a triangle pointing at a bar. Current flows in the direction of the triangle, and the bar is the cathode. An LED adds two small arrows pointing outward.
- **NPN transistor:** arrow on the emitter pointing **out**; PNP points **in**.
- **MOSFET:** gate drawn as a separate line beside the channel.
- **Battery:** long and short parallel lines; the long line is positive.
- **Op-amp:** a triangle with + and − inputs.
- **IC:** a rectangle with numbered, named pins.

## How to read one

1. Find the **power input** and follow it to see what voltage each section gets (regulators, fuses, protection diodes).
2. Find the **brain** (microcontroller or main IC) and note what connects to each of its pins.
3. Break the rest into **blocks**: sensor inputs, outputs (LEDs, motors), communication, and so on.
4. For each block, ask what each part is for. Decoupling capacitors (100 nF next to each IC power pin) and pull-up resistors (to the supply) are everywhere and become easy to recognise.

Schematics turn into boards in [[pcb-design-kicad]]. See [[electronic-components]].
