---
title: Small Off-Grid Solar Systems
kind: article
grade: B
tags: solar, battery, power, off grid, charge controller, inverter, watts, amp hours
summary: A small solar system is panel → charge controller → battery → loads, with a fuse close to the battery. Size the battery by daily watt-hours and the panel by your local peak sun hours.
caution: Batteries can deliver huge currents and start fires. Always fuse the positive lead close to the battery. Mains-voltage (120 V / 230 V) wiring and grid-tied systems must be done by a qualified electrician.
sources:
  - US Department of Energy, Off-Grid or Stand-Alone Renewable Energy Systems
  - NREL, PVWatts and solar resource data (peak sun hours)
  - Manufacturer guidance for charge controllers and LiFePO4 batteries; NEC Article 690 principles
---
## The parts

![Basic 12 V solar system: panel, charge controller, fused battery, DC loads and an optional inverter](solar-system.svg)

1. **Solar panel(s)**: convert sunlight to DC power. Rated in watts (W) under ideal conditions.
2. **Charge controller**: stops the battery overcharging. **MPPT** controllers harvest 10% to 30% more than cheaper **PWM** ones, especially in the cold or with higher panel voltages.
3. **Battery**: stores energy. LiFePO4 (lithium iron phosphate) lasts thousands of cycles and can be used to about 80% to 90% of capacity. Lead-acid is cheaper but should not be regularly drained below about 50%.
4. **Fuses or breakers**: one on the battery positive lead, as close to the terminal as possible, and others between each part.
5. **Inverter** (optional): turns 12 V DC into mains AC for ordinary appliances. Runs at 85% to 95% efficiency and draws some power even when idle.

## The key formulas

- **Power:** watts = volts × amps (W = V × A).
- **Energy:** watt-hours = watts × hours. A 10 W light for 5 hours uses 50 Wh.
- **Battery energy:** Wh = amp-hours × volts. A 100 Ah 12.8 V LiFePO4 battery holds about 1,280 Wh.

## Sizing a system: worked example

Daily needs: LED lights 20 W × 5 h = 100 Wh; phone and radio 30 Wh; laptop 60 W × 3 h = 180 Wh; 12 V fridge averaging 40 W × 24 h = 960 Wh. **Total ≈ 1,270 Wh per day.**

- **Battery:** for 1 day of autonomy on LiFePO4 at 80% usable: 1,270 ÷ 0.8 ≈ 1,600 Wh → about 125 Ah at 12.8 V. For 2 cloudy days, double it.
- **Panel:** divide daily Wh by your local **peak sun hours** (about 3 in a northern winter to 6 in a sunny summer) and allow about 25% for losses: 1,270 ÷ 4 × 1.25 ≈ **400 W** of panels.
- **Controller:** panel watts ÷ battery volts × 1.25: 400 ÷ 12 × 1.25 ≈ 42 A → a 40 to 50 A MPPT controller.

## Wiring tips

- Connect the **battery to the controller first**, then the panel, so the controller detects the system voltage. Disconnect in reverse order.
- Use cable thick enough for the current and run length: low voltage means high current. Keep runs short. Use a voltage-drop calculator and aim for under 3% drop.
- Above about 1,000 W of loads, a 24 V or 48 V system needs thinner cables and is more efficient.
- Point panels towards the equator, tilted at roughly your latitude, and keep them free of shade: a shadow on one cell can cut a panel's output dramatically.

See [[ohms-law-power]] for the electrical basics and [[generator-safety]] for backup power.
