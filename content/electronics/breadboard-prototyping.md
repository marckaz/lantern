---
title: Prototyping on a Breadboard
kind: article
grade: A
tags: breadboard, prototyping, jumper wires, circuit, electronics, beginner, solderless
summary: A solderless breadboard connects holes in short groups: each row of five holes on either side of the centre gap is one connection, and the long rails along the edges carry power and ground. Build in small steps and test as you go.
sources:
  - Manufacturer datasheets for standard 830-point solderless breadboards
  - SparkFun, How to Use a Breadboard (CC BY-SA tutorial)
  - Paul Scherz and Simon Monk, Practical Electronics for Inventors, 4th edition
---
## How the holes connect

- The **main area** has numbered rows. In each row, the **five holes on one side** of the centre gap (a to e) are connected together. The five on the other side (f to j) are a separate connection.
- The **centre gap** is sized for chips (DIP ICs): place the IC across it so each pin gets its own row.
- The **power rails** run along the long edges, usually marked red (+) and blue (−). On many full-size boards the rails are **split in the middle**: bridge them with a jumper if you need power along the whole length. Check with a multimeter ([[multimeter-use]]).

## Good habits

1. **Plan first:** sketch the schematic ([[reading-schematics]]) and decide where each part goes.
2. **Power off** while placing parts.
3. **Colour code wires:** red for positive supply, black for ground, other colours for signals.
4. **Keep leads short and flat** to the board: long loops pick up noise and get knocked out.
5. **Build and test in stages.** Get the power and one LED working, then add the next block.
6. **Add a 100 nF decoupling capacitor** across the supply pins of each chip, as close as possible.
7. **Label** anything confusing with a small strip of tape.

## Common mistakes

- Putting both legs of a part in the **same row**, which shorts it out.
- Forgetting that a rail is split in the middle.
- Polarised parts the wrong way round: LEDs, diodes, electrolytic capacitors.
- Wires not pushed fully into the hole. Worn breadboards develop loose contacts.
- Too much current: breadboard contacts are rated for about **1 A** and only low voltages. Never use breadboards for mains.

## Powering a breadboard

- A USB breadboard power module gives 5 V and 3.3 V rails.
- A bench supply with current limiting set low is safest for testing new circuits.
- A microcontroller board can power small circuits from its 5 V or 3.3 V pin within its limits ([[microcontrollers-intro]]).

## First project: LED with a button

1. 5 V to the red rail, ground to the blue rail.
2. A 330 Ω resistor from the red rail to a row; the LED's long leg (anode) in the same row; its short leg in the next row ([[led-resistor]]).
3. A push button bridging that next row and the blue rail.
4. Power up and press the button: the LED lights.

## From breadboard to permanent

When it works, transfer the circuit to **stripboard** or **perfboard** and solder it ([[soldering-basics]]), or design a printed circuit board ([[pcb-design-kicad]]).
