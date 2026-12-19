---
title: Making Circuit Boards at Home (Toner Transfer and Etching)
kind: article
grade: B
tags: pcb, etching, toner transfer, ferric chloride, sodium persulfate, diy, circuit board, drilling, homemade
summary: Print the copper layer on a laser printer, iron the toner onto clean copper-clad board, etch away the bare copper in ferric chloride or sodium persulfate, strip the toner with acetone, then drill the holes.
caution: Etchants are corrosive and stain permanently. Wear chemical-resistant gloves and goggles, work with ventilation, use only plastic or glass containers, and never pour used etchant down the drain: it contains dissolved copper, which is toxic to aquatic life. Take it to a household hazardous waste collection. Never mix different etchants or acids.
sources:
  - Etchant manufacturer instructions and safety data sheets (ferric chloride, sodium persulfate)
  - Common hobbyist practice for toner transfer (widely documented method)
  - Local hazardous waste disposal regulations
---
## What you need

- Copper-clad board (FR-4 or FR-1, single- or double-sided)
- A **laser** printer (inkjet does not work) and glossy paper (magazine pages, photo paper or toner transfer paper)
- A clothes iron or a laminator
- Etchant: **ferric chloride** (brown, works at room temperature, faster when warm) or **sodium persulfate** (clear, so you can see progress; needs warming)
- Plastic tray, plastic tongs, gloves, goggles, old clothes
- Acetone, fine scouring pad, small drill press or rotary tool with carbide bits (0.8 mm for most parts, 1.0 mm for headers)

## 1. Print the artwork

- In KiCad, plot or print only the copper layer at **100% scale**, black, with no fill on pads, and drill marks set to **small** (they guide the drill bit). See [[pcb-design-kicad]].
- **Orientation:** the toner is pressed face-down, so the image flips. For the **front copper** (F.Cu), print **mirrored**. For the **back copper** (B.Cu) as seen in KiCad, print **not mirrored**. Text on copper is your check: it should read backwards on the paper for the front layer.

## 2. Clean the copper

Scrub the copper with a fine scouring pad until bright, then wipe with isopropyl alcohol or acetone. From now on hold it only by the edges: fingerprints stop the toner sticking.

## 3. Transfer

1. Place the print toner-side down on the copper and tape it.
2. Press firmly with an iron on its hottest setting (no steam) for 2 to 4 minutes, moving slowly; or pass it through a laminator 5 to 10 times.
3. Let it cool, then soak in warm water for 10 to 20 minutes and gently rub the paper away.
4. Inspect: fill small gaps with a fine permanent marker. If it is bad, scrub it off and repeat.

## 4. Etch

1. Pour etchant into the plastic tray, about 1 to 2 cm deep. Warm it by standing the tray in hot water (about 40 to 50 °C) to speed things up.
2. Put the board in copper-side up and **agitate** gently and continuously.
3. Check every few minutes. Ferric chloride usually takes 10 to 30 minutes. Remove the board as soon as all bare copper is gone: leaving it longer eats under the traces.
4. Rinse well under running water.

## 5. Finish

1. Remove the toner with acetone to expose the copper traces.
2. Drill holes at the marks with a drill press if you can: carbide bits are very sharp but brittle and snap easily if the drill wobbles. Wear safety glasses, and a dust mask, because fibreglass dust is an irritant.
3. Optional: protect copper from tarnish with a thin coat of solder (tinning), flux lacquer, or a clear coat, leaving pads bare.
4. Check every trace for breaks and shorts with continuity mode on a meter ([[multimeter-use]]) before soldering ([[soldering-basics]]).

## Tips

- Design single-sided boards with wide traces (0.5 mm or more) and big pads, and use wire jumpers instead of a second layer.
- A ground pour reduces the amount of copper to etch and makes etchant last longer.
- Store etchant in a labelled, sealed plastic bottle away from children and metal. Ferric chloride can be reused until it becomes very slow.

## Alternatives

- **Order boards**: low-cost fabricators make professional double-sided boards from your Gerbers, often for a few dollars plus shipping, which is usually better for anything complex.
- **UV photoresist** boards with a printed transparency give finer detail than toner transfer.
- **CNC isolation milling** cuts the copper away with no chemicals.
- **Perfboard** or **stripboard** needs no etching at all.
