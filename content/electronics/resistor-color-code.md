---
title: Resistor Colour Code
kind: article
grade: A
tags: resistor, colour code, color code, bands, electronics, components, smd code
summary: Read bands from the end opposite the gold or silver band. On 4-band resistors, the first two bands are digits, the third is the multiplier and the fourth is tolerance. Black 0, brown 1, red 2, orange 3, yellow 4, green 5, blue 6, violet 7, grey 8, white 9.
sources:
  - IEC 60062, Marking codes for resistors and capacitors
  - All About Circuits, resistor colour codes reference
---
![4-band example: yellow, violet, red, gold = 4, 7, × 100 = 4,700 Ω (4.7 kΩ) ± 5%](resistor-bands.svg)

## The colours

| Colour | Digit | Multiplier | Tolerance |
|---|---|---|---|
| Black | 0 | × 1 | |
| Brown | 1 | × 10 | ± 1% |
| Red | 2 | × 100 | ± 2% |
| Orange | 3 | × 1 k | |
| Yellow | 4 | × 10 k | |
| Green | 5 | × 100 k | ± 0.5% |
| Blue | 6 | × 1 M | ± 0.25% |
| Violet | 7 | × 10 M | ± 0.1% |
| Grey | 8 | | ± 0.05% |
| White | 9 | | |
| Gold | | × 0.1 | ± 5% |
| Silver | | × 0.01 | ± 10% |

A common memory aid is "**B**ad **B**eer **R**ots **O**ur **Y**oung **G**uts **B**ut **V**odka **G**oes **W**ell": black, brown, red, orange, yellow, green, blue, violet, grey, white.

## Reading them

- **4 bands:** digit, digit, multiplier, tolerance. Brown, black, orange, gold = 1, 0, × 1,000 = **10 kΩ ± 5%**.
- **5 bands:** digit, digit, digit, multiplier, tolerance. Brown, black, black, red, brown = 1, 0, 0, × 100 = **10 kΩ ± 1%**.
- Start from the end **away** from the gold or silver band, or the end where bands are bunched together.
- When in doubt, measure it with a multimeter ([[multimeter-use]]), out of circuit.

## Surface-mount (SMD) codes

- **3 digits:** two digits and a multiplier power: `472` = 47 × 10² = 4.7 kΩ; `103` = 10 kΩ.
- **4 digits:** three digits and a multiplier power: `1002` = 100 × 10² = 10 kΩ.
- **R marks the decimal point:** `4R7` = 4.7 Ω.
- **EIA-96** (two digits and a letter, e.g. `01C`) needs a lookup table: 01 = 100, C = × 100, so 10 kΩ.

## Standard values (E12 series)

Resistors come in standard steps. E12 (10% tolerance) values in each decade: **10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82**, then × 10, × 100 and so on. Round a calculated value to the nearest standard one, usually upwards for current limiting ([[led-resistor]]).
