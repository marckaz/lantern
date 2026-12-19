---
title: Soldering Through-Hole Parts
kind: article
grade: B
tags: soldering, solder, iron, flux, pcb, through hole, desoldering, electronics
summary: Heat the pad and the lead together for 1 to 2 seconds, feed solder into the joint (not onto the iron), remove the solder then the iron. A good joint is shiny and shaped like a small volcano.
caution: The iron tip is around 350 °C (660 °F). Always return it to its stand. Solder in a ventilated space or with fume extraction, as flux smoke irritates the lungs. Wash your hands after handling leaded solder, and keep food and drink away from the bench.
sources:
  - IPC J-STD-001 and IPC-A-610, Acceptability of Electronic Assemblies (industry standard for joint quality)
  - NASA-STD-8739.3, Soldered Electrical Connections (workmanship standard)
  - Adafruit Guide to Excellent Soldering (tutorial)
---
## Equipment

- **Temperature-controlled iron**, 40 to 80 W, with a chisel tip of about 2 mm for general work.
- **Solder:** 0.6 to 0.8 mm rosin-core. **Leaded 63/37** (melts at 183 °C) is easiest to use; **lead-free SAC305** (melts at about 217 °C) is required for products in many regions and needs a hotter iron.
- **Flux** pen or paste, brass-wool tip cleaner, flush cutters, tweezers, helping hands or a PCB holder, and safety glasses (clipped leads fly).

## Temperature

| Solder | Typical tip temperature |
|---|---|
| Leaded 63/37 or 60/40 | 315 to 350 °C (600 to 660 °F) |
| Lead-free | 350 to 380 °C (660 to 715 °F) |

Use the lowest temperature that makes a joint in 2 to 3 seconds. Too hot burns flux and lifts pads.

## Making a joint

1. **Tin the tip:** melt a little solder on the clean tip so it is shiny.
2. Insert the part, bend the leads slightly outward to hold it, flip the board.
3. **Touch the iron** so it contacts **both** the pad and the lead at once.
4. After 1 to 2 seconds, **feed solder into the joint** on the side opposite the iron, not onto the iron itself. It should flow around the lead and across the pad.
5. **Remove the solder, then the iron.** Do not move the part until the solder sets (about a second).
6. Clip the lead just above the joint.

## Good and bad joints

| Joint | Looks like | Fix |
|---|---|---|
| Good | Shiny (or satin for lead-free), smooth concave "volcano", pad fully covered | — |
| Cold | Dull, grainy, lumpy; may crack | Reheat with a touch of flux |
| Too little | Pad or hole not filled | Add a little more solder |
| Blob | Ball sitting on top of the pad | Reheat and remove excess with wick |
| Bridge | Solder joining two pads | Drag the iron between them with flux, or use wick |
| Lifted pad | Copper pad peeled off the board | Too much heat or force; repair with a wire |

## Desoldering

- **Solder wick (braid):** lay it on the joint, press the iron on top, and the melted solder soaks in. Cut off the used part.
- **Solder sucker:** melt the joint, place the nozzle and press the button.
- Adding fresh solder to an old joint first makes it easier to remove.

## Order of assembly

Solder the lowest parts first (resistors, diodes), then taller ones (sockets, capacitors, connectors). Check orientation of polarised parts (diodes, electrolytics, LEDs, ICs) **before** soldering.

Clean flux residue with isopropyl alcohol if the flux is not "no-clean". Inspect every joint, then check for shorts with a [[multimeter-use]] continuity test before powering up. See [[pcb-design-review]].
