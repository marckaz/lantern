---
title: Electrical Safety for Makers
kind: article
grade: A
tags: electrical safety, shock, mains, high voltage, capacitors, lithium battery, rcd, gfci, fire
summary: Low-voltage battery projects (under about 30 V DC) are generally safe to touch. Mains electricity, charged capacitors and lithium batteries are not. Always disconnect power before working, and protect circuits with fuses and RCDs or GFCIs.
caution: If someone is being electrocuted, do not touch them until the power is off. Switch it off at the source, or push them clear with a dry, non-conductive object such as a wooden broom handle. Then call emergency services and start CPR if they are not breathing.
sources:
  - US OSHA, Electrical Safety (29 CFR 1910 Subpart S, general guidance)
  - IEC 60479-1, Effects of current on human beings and livestock
  - UK Health and Safety Executive, Electricity at work: safe working practices (HSG85)
  - US CPSC and UL guidance on lithium-ion battery fires
---
## Why current kills

It is current through the body, especially across the chest, that does harm. Currents of only tens of milliamps through the chest can stop the heart. Mains voltage (120 V or 230 V AC) can easily drive that much current through skin, especially wet skin. Under about **30 V DC** (most battery and USB projects), the risk of shock is very low, but burns and fires from short circuits are still possible.

## Mains voltage rules

- Treat all mains wiring as live until you have **proved it dead** with a tester that you have just checked on a known live source.
- **Unplug or switch off and lock out** before opening anything. Keep the plug in sight.
- Work with **one hand** when probing live circuits, so current does not cross your chest. Better still, do not probe live mains at all unless trained.
- Use enclosed, fused, earthed designs and proper strain relief for any project that connects to mains. Use certified power adapters rather than building mains power supplies.
- Fixed household wiring is often legally restricted to licensed electricians. Check local rules.

## RCDs and GFCIs

A residual current device (RCD, UK/EU) or ground-fault circuit interrupter (GFCI, US) cuts power in milliseconds when current leaks to earth (US GFCIs at about 5 mA, typical RCDs at 30 mA). Test them monthly with the test button. Use one for outdoor and workshop sockets.

## Stored energy

- **Large capacitors** can hold a dangerous charge long after unplugging. This includes microwave ovens (never open them), camera flashes, old CRT displays and switch-mode power supplies. Leave these to trained people, or discharge through a suitable resistor while watching the voltage on a meter.
- **Lithium batteries** (Li-ion, LiPo) can catch fire if shorted, punctured, overcharged or damaged. Use protected cells and proper chargers, fuse the battery output, never charge unattended overnight, and store damaged batteries outdoors in a metal tin. A lithium fire needs lots of water to cool it, or a fire extinguisher rated for it; get people out and call the fire service.
- **Lead-acid batteries** can deliver hundreds of amps: a spanner across the terminals can melt and cause severe burns. Remove rings and watches.

## Bench habits

- Use a bench power supply with current limiting, set just above what the circuit needs, when testing new boards.
- Fuse everything powered by a battery, close to the battery.
- Keep drinks away; work on a non-conductive mat.
- Wear safety glasses when cutting leads, soldering or testing electrolytic capacitors.

See [[burns]] for treating electrical burns, [[cpr-adult]], and [[multimeter-use]].
