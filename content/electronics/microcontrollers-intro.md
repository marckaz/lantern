---
title: Getting Started with Microcontrollers
kind: article
grade: A
tags: microcontroller, arduino, esp32, raspberry pi pico, micropython, gpio, embedded, programming, sensors
summary: A microcontroller is a tiny computer that reads inputs and controls outputs. Arduino boards (5 V), the ESP32 (3.3 V, Wi-Fi) and the Raspberry Pi Pico (3.3 V, MicroPython) are good first choices. Never feed 5 V into a 3.3 V pin.
sources:
  - Arduino documentation and language reference (docs.arduino.cc)
  - Espressif ESP32 datasheet and technical reference manual
  - Raspberry Pi, RP2040 datasheet and Raspberry Pi Pico Python SDK (MicroPython)
---
## Choosing a board

| Board | Logic voltage | Language | Good for |
|---|---|---|---|
| Arduino Uno / Nano (ATmega328P) | 5 V | Arduino C++ | Learning, simple sensors and outputs, huge example library |
| ESP32 | 3.3 V | Arduino C++ or MicroPython | Wi-Fi and Bluetooth projects, more speed and memory |
| Raspberry Pi Pico (RP2040 / RP2350) | 3.3 V | MicroPython or C/C++ | Cheap, beginner-friendly Python on hardware |

Download the IDE, board packages and documentation while you have internet: they then work offline.

## Hello world: blink an LED

Arduino C++ (pin 13 has an on-board LED on an Uno):

```cpp
void setup() {
  pinMode(13, OUTPUT);
}

void loop() {
  digitalWrite(13, HIGH);
  delay(500);              // milliseconds
  digitalWrite(13, LOW);
  delay(500);
}
```

MicroPython on a Raspberry Pi Pico:

```python
from machine import Pin
import time

led = Pin("LED", Pin.OUT)   # on-board LED (Pico W / Pico 2); use Pin(25, Pin.OUT) on the original Pico
while True:
    led.toggle()
    time.sleep(0.5)
```

## Inputs: reading a button

Wire a button from the pin to ground and turn on the internal **pull-up** resistor. The pin reads HIGH normally and LOW when pressed:

```cpp
pinMode(2, INPUT_PULLUP);
if (digitalRead(2) == LOW) { /* pressed */ }
```

Mechanical buttons "bounce": ignore changes for about 20 to 50 ms after the first one.

## Analogue inputs

`analogRead(A0)` on an Uno returns 0 to 1023 for 0 to 5 V. ESP32 and Pico ADCs are 12-bit (0 to 4095) for 0 to 3.3 V; the Pico's MicroPython `read_u16()` scales to 0 to 65535. Use a voltage divider ([[ohms-law-power]]) to bring higher voltages into range.

## Rules that save boards

1. **Voltage levels:** never connect a 5 V signal to a 3.3 V pin. Use a divider or level shifter.
2. **Pin current:** pins supply only a few to about 20 mA. Drive LEDs through a resistor ([[led-resistor]]) and anything bigger (motors, relays, LED strips) through a transistor or MOSFET ([[electronic-components]]).
3. **Inductive loads** (motors, relays, solenoids) need a **flyback diode** across them.
4. **Common ground:** when powering parts from separate supplies, connect their grounds together.
5. **Power:** USB gives 5 V at up to 500 mA on standard ports; motors usually need their own supply.

## Next steps

Sensors (temperature, light, motion), displays, logging data to an SD card, and turning a breadboard prototype into a permanent board ([[pcb-design-kicad]]). See [[programming-fundamentals]] if code is new to you.
