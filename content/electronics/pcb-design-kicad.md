---
title: Designing a PCB in KiCad
kind: article
grade: A
tags: pcb, kicad, circuit board, layout, gerber, routing, footprints, drc, design, fabrication
summary: Draw the schematic, run the electrical rules check, assign footprints, lay out and route the board, pour ground, run the design rules check, then export Gerber and drill files for a fab house or home etching.
sources:
  - KiCad documentation, Getting Started, Schematic Editor and PCB Editor (docs.kicad.org, KiCad 8 and 9)
  - IPC-2221B, Generic Standard on Printed Board Design (trace width and clearance)
  - Typical low-cost PCB fabricator capability tables (2-layer, 1 oz copper)
---
KiCad is free, open-source and works fully offline once installed. These steps follow KiCad 8 and 9; older versions are similar.

## 1. Schematic

1. Create a project: **File → New Project**. Open the **Schematic Editor**.
2. Place symbols (**A**), wire them (**W**), and add power and ground symbols (**P**). Use net labels (**L**) to keep the drawing tidy. See [[reading-schematics]].
3. **Annotate** to give every part a reference (R1, C1, U1).
4. Run the **Electrical Rules Check (ERC)** and fix every error. Unconnected pins that are meant to be unused get a "no connect" flag (**Q**).

## 2. Footprints

A footprint is the copper pattern a part solders to. Open **Assign Footprints** and choose one for each symbol, matching the **exact** package you will buy (for example `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` or `Capacitor_SMD:C_0805_2012Metric`). Check pin numbering against the datasheet, especially for transistors and regulators.

## 3. Board layout

1. Open the **PCB Editor** and choose **Update PCB from Schematic** (**F8**). Parts appear with "ratsnest" lines showing connections still to route.
2. Draw the board outline on the **Edge.Cuts** layer. Add mounting holes.
3. **Place parts thoughtfully** before routing. This is most of the work:
   - Connectors at the board edge.
   - Decoupling capacitors as close as possible to each IC power pin.
   - Keep high-current paths short and away from sensitive signals.
   - Group each functional block together.

## 4. Routing

Route traces with **X**. Rough widths for **1 oz (35 µm) outer-layer copper** at a 10 °C temperature rise (IPC-2221):

| Current | Minimum width |
|---|---|
| Signals (under 0.3 A) | 0.25 mm (10 mil) is a comfortable default |
| 1 A | 0.3 mm (12 mil) |
| 2 A | 0.8 mm (30 mil) |
| 3 A | 1.4 mm (55 mil) |

Use a trace-width calculator for real power designs, and go wider when you can. For **home etching**, use at least 0.4 to 0.5 mm traces and 0.4 mm clearances.

Typical cheap fab limits are about 0.15 mm (6 mil) trace and spacing and 0.3 mm minimum drill. Set these in **Board Setup → Design Rules**.

Other tips: avoid 90° corners on fast signals; use vias (**V**) to change layers; keep the return path for each signal in mind.

## 5. Ground pour

Add a filled zone on the bottom layer (or both) connected to **GND** (**Ctrl+Shift+Z**). It lowers noise, helps heat spread and, for home etching, means much less copper to remove. Press **B** to refill zones after changes.

## 6. Check

- Run the **Design Rules Check (DRC)** and fix every error and unconnected item.
- Use the **3D viewer** (**Alt+3**) to check that parts fit and connectors face outwards.
- Print the layout at 1:1 and lay your real parts on it to check footprints.

## 7. Export for manufacture

**File → Fabrication Outputs → Gerbers**. Plot F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen and Edge.Cuts (and F.Paste for SMD stencils). Then **Generate Drill Files** (Excellon). Zip the files and open them in KiCad's **Gerber Viewer** to check before ordering.

To etch at home, print the copper layer instead: see [[diy-pcb-etching]]. Review everything with the [[pcb-design-review]] checklist first.
