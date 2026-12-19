---
title: Power Supplies and Voltage Regulators
kind: article
grade: A
tags: power supply, voltage regulator, linear regulator, ldo, buck converter, 7805, ams1117, efficiency, heat
summary: A linear regulator such as the 7805 is simple and quiet but burns the excess voltage as heat, P = (V_in − V_out) × I. A switching buck converter is 80% to 95% efficient and stays cool. Pick by power loss, dropout voltage and noise needs.
sources:
  - Texas Instruments / onsemi datasheets for LM7805 / MC7805 linear regulators
  - Advanced Monolithic Systems AMS1117 datasheet
  - Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd edition (2015), chapter 9
---
## Linear regulators

A linear regulator acts like an automatically adjusted resistor: it drops the extra voltage and turns it into heat.

**Heat: P = (V_in − V_out) × I_load**

| Example | Heat | Verdict |
|---|---|---|
| 7805: 9 V in, 5 V out, 100 mA | (9 − 5) × 0.1 = 0.4 W | Fine without a heatsink |
| 7805: 12 V in, 5 V out, 500 mA | (12 − 5) × 0.5 = 3.5 W | Needs a sizable heatsink |
| AMS1117-3.3: 5 V in, 3.3 V out, 300 mA | 1.7 × 0.3 = 0.51 W | Warm; fine on a board with copper area |

A TO-220 package with no heatsink can only shed about 1 to 2 W before it gets too hot and shuts down.

**Dropout voltage:** the input must be higher than the output by at least this much.

- 78xx series (7805): about **2 V**, so a 7805 needs at least about 7 V in.
- AMS1117: about **1.1 to 1.3 V**.
- Modern **LDO** (low-dropout) regulators: 0.1 to 0.5 V.

**Capacitors:** follow the datasheet. The 7805 typically needs about 0.33 µF on the input and 0.1 µF on the output. Some LDOs (including the AMS1117) need a specific output capacitor, often 10 µF or more, to stay stable.

Linear regulators are best when the voltage drop and current are small, or when you need very low noise (audio, sensitive analogue circuits).

## Switching (buck) converters

A buck converter switches the input on and off rapidly and smooths it with an inductor and capacitors. Efficiency is typically **80% to 95%**, so little heat is produced even with large voltage drops.

- Example: 12 V to 5 V at 2 A: output 10 W; at 90% efficiency the input is about 11.1 W and only about 1.1 W becomes heat. A linear regulator would waste 14 W.
- Ready-made modules (based on chips such as the MP1584 or LM2596) are cheap and adjustable. **Set the output voltage with a multimeter before connecting your circuit** ([[multimeter-use]]).
- Downsides: some electrical noise (ripple), which matters for radios and audio, and more parts if you design your own.
- **Boost** converters step voltage up, for example from one lithium cell to 5 V. **Buck-boost** converters do both.

## Choosing a supply

1. Add up the current of everything on each voltage rail, plus 25% to 50% margin.
2. Work out the heat for a linear regulator. If it is more than about 0.5 to 1 W, consider a buck converter.
3. Check the minimum input voltage (dropout) when batteries are nearly flat.
4. Add input protection: a fuse, plus a series diode or a P-channel MOSFET against reverse polarity.
5. Put a bulk capacitor (10 to 100 µF) at the input and 100 nF decoupling capacitors at each chip ([[pcb-design-review]]).

## Batteries as supplies

See [[battery-care]] for voltages as batteries discharge, and [[solar-power-basics]] for solar setups. A 12 V lead-acid system actually ranges from about 11.8 to 14.7 V, so circuits must handle that whole range.
