---
title: PCB Design Review and First Power-Up Checklist
kind: checklist
grade: B
tags: pcb, checklist, design review, kicad, bring up, testing, fabrication
summary: Check these before sending a board to fab or etching it, and before powering a newly assembled board for the first time.
sources:
  - KiCad documentation, Design Rules Check and fabrication outputs
  - Common electronics engineering design-review practice
---
## Schematic

- [ ] ERC passes with no unexplained errors
- [ ] Every IC has a decoupling capacitor (typically 100 nF) at each power pin, plus a bulk capacitor near the supply input
- [ ] Reverse-polarity protection and a fuse on the power input
- [ ] Pull-up or pull-down resistors on reset, enable and boot pins as the datasheet requires
- [ ] Flyback diodes across relays, motors and solenoids
- [ ] Voltage levels match between every connected pair of parts (3.3 V vs 5 V)
- [ ] Test points on power rails and key signals

## Footprints and parts

- [ ] Every footprint matches the exact package you will buy
- [ ] Transistor, regulator and diode pinouts checked against the datasheet
- [ ] Polarity marks visible on the silkscreen for diodes, LEDs, electrolytic capacitors and IC pin 1
- [ ] 1:1 printout checked with real parts laid on it
- [ ] Every part is actually available to buy (check stock)

## Layout

- [ ] DRC passes with the fab's (or your home-etching) rules
- [ ] Power traces wide enough for their current ([[pcb-design-kicad]])
- [ ] Decoupling capacitors right next to their pins
- [ ] Connectors at the edge, facing the right way, with labels
- [ ] Mounting holes clear of traces and parts
- [ ] Ground pour filled and connected; no isolated copper islands
- [ ] Silkscreen readable, not over pads; board name, version and date added
- [ ] 3D view checked for collisions

## Outputs

- [ ] Gerbers and drill files opened and checked in a Gerber viewer
- [ ] Board outline closed on Edge.Cuts
- [ ] For home etching: correct mirroring and 100% scale ([[diy-pcb-etching]])

## First power-up

- [ ] Inspect every joint under magnification ([[soldering-basics]])
- [ ] Continuity check: **no short** between power and ground ([[multimeter-use]])
- [ ] Power from a current-limited bench supply, starting with a low current limit
- [ ] Check each rail's voltage before inserting socketed chips
- [ ] Feel for hot parts in the first seconds; switch off at once if anything heats up or smells
- [ ] Load a simple test program before the real one ([[microcontrollers-intro]])
- [ ] Note any fixes and patch wires so the next revision includes them
