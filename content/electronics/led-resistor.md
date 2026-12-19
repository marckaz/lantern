---
title: Choosing an LED Resistor
kind: article
grade: A
tags: led, resistor, current limiting, ohms law, electronics, beginner, circuit
summary: R = (supply voltage − LED forward voltage) ÷ LED current. For a red LED (about 2 V) at 10 mA from 5 V, R = (5 − 2) ÷ 0.010 = 300 Ω, so use 330 Ω.
sources:
  - Typical LED manufacturer datasheets (forward voltage and maximum current)
  - Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd edition (2015)
---
## Why an LED needs a resistor

An LED is a diode: once the voltage across it passes its **forward voltage**, its current rises very steeply. Connected straight to a battery it will draw too much current and burn out, often instantly. A series resistor sets the current.

![LED circuit: supply positive → resistor → LED anode (long leg) → LED cathode (flat side) → ground](led-circuit.svg)

## The formula

**R = (V_supply − V_f) ÷ I**

- **V_supply**: your supply voltage.
- **V_f**: the LED's forward voltage (from its datasheet, or the typical values below).
- **I**: the current you want, in **amps** (10 mA = 0.010 A).

| LED colour | Typical V_f |
|---|---|
| Infrared | 1.2 to 1.5 V |
| Red | 1.8 to 2.2 V |
| Yellow, orange | 2.0 to 2.2 V |
| Green (modern bright) | 2.8 to 3.4 V |
| Blue, white | 2.8 to 3.4 V |

Ordinary 5 mm indicator LEDs are usually rated 20 mA maximum. **5 to 10 mA** is bright enough for indicators and extends life.

## Worked examples

1. **Red LED on 5 V at 10 mA:** R = (5 − 2) ÷ 0.010 = 300 Ω → use **330 Ω** (next standard value up). Power: (5 − 2) × 0.010 = 0.03 W; a ¼ W resistor is plenty.
2. **White LED on 3.3 V at 5 mA:** R = (3.3 − 3.0) ÷ 0.005 = 60 Ω → use **68 Ω**. With so little voltage headroom, brightness varies a lot between LEDs.
3. **Blue LED on 12 V at 15 mA:** R = (12 − 3.1) ÷ 0.015 ≈ 593 Ω → use **680 Ω**. Power: 8.9 × 0.013 ≈ 0.12 W, fine for ¼ W.

## Several LEDs

- **In series** (one resistor): R = (V_supply − sum of V_f) ÷ I. The supply must be higher than the total V_f.
- **In parallel**: give **each LED its own resistor**. Sharing one resistor lets one LED hog the current.

## From a microcontroller pin

Most microcontroller pins can safely supply about 10 to 20 mA (check the datasheet; many ESP32 and RP2040 pins are best kept under 12 mA). For more current, switch the LED with a transistor ([[electronic-components]]).

## Getting the polarity right

The **anode** (+) is the longer leg; the **cathode** (−) has the flat edge on the rim. A reversed LED simply stays off at low voltages, but more than about 5 V in reverse can damage it.

See [[ohms-law-power]] and [[resistor-color-code]].
