# Vendor documentation — TENSTAR TS-ESP32-S3

Consolidated transcription of everything the manufacturer ships: the AliExpress
product page, the product-description graphic, and the "TENSTAR ROBOT
TS-ESP32-S3 Development Board User Manual" text (full copy in
[`../Inspirations/Datasheet.txt`](../Inspirations/Datasheet.txt)).

| Source | Where |
|---|---|
| Product listing | <https://de.aliexpress.com/i/1005006590631744.html> (item `1005006590631744`, listed price ≈ 17 €, 4.8/5 from 76 reviews) |
| Listing title | *TENSTAR TS-ESP32-S3 Development Board With 1.14 Inch TFT Display With BMP280 and QMI8658C Sensor Learn to Program ESP32 S3 For Arduino* |
| Product-description graphic (full size) | [`vendor-product-description.avif`](vendor-product-description.avif) — [PNG-converted copy](vendor-product-description.jpg) |
| User manual text | [`../Inspirations/Datasheet.txt`](../Inspirations/Datasheet.txt) |
| Board photo (front + back) | [`board-front-back.png`](board-front-back.png) |
| Firmware of the shipped board | [`../firmware_backup/`](../firmware_backup/) |

⚠️ **Nothing below is hardware-verified.** It is what the vendor claims. For the
pin map and behaviour actually measured on this board see the
[README](../README.md#pin-map) — it differs from the vendor material in several
places (see [Conflicts with the vendor doc](#conflicts-with-the-vendor-doc)).

---

## 1. Description (as published by the vendor)

> This is a development board with 1.14-inch TFT display based on the
> ESP32S3FH4R2 chip, it has a PH2.0-2P power interface, can access 3.7V lithium
> battery, and can charge the lithium battery through USB. Support Arduino,
> CircuitPython development.

### Specifications

| Feature | Vendor specification |
|---|---|
| Microcontroller | ESP32-S3FH4R2 (4 MB flash, 2 MB PSRAM in-package) |
| Display | 1.14" TFT |
| Sensors | BMP280 (barometric pressure + temperature), QMI8658C (6-axis IMU) |
| Power input | USB Type-C (5 V), PH2.0-2P (3.7 V LiPo) |
| Output voltage | 3.3 V, up to 500 mA peak (on the `3V` header pins) |
| Dimensions | 50.8 mm × 22.9 mm |
| Weight | 9 g |
| Package type | SMD |

### Feature list

- Microcontroller: ESP32S3FH4R2
- Display: integrated 1.14" TFT
- Sensors: BMP280 (pressure, temperature), QMI8658C (accelerometer + gyroscope)
- Connectivity: USB Type-C for power and data
- Power options: USB Type-C (5 V) or 3.7 V lithium battery via PH2.0-2P
- Battery charging: onboard Li-ion charger fed from USB
- Development support: Arduino IDE and CircuitPython
- GPIO: I2C, SPI, UART, I2S, PWM available on the header pins
- Buttons: BOOT and RST

---

## 2. Power interface

- **USB Type-C** — any USB-C cable powers the board and, with a battery
  connected, charges it. Data goes over the same connector (native USB-Serial-JTAG).
- **PH2.0-2P** — any 3.7 V/4.2 V lithium cell of 250 mAh or more. With both USB
  and battery attached, USB powers the board and charges the battery.
- **CHG LED** — green, lit while charging, off when the charge is complete.
  **Blinks rapidly when no battery is connected.**
- **GND** — common ground for all supplies and logic.
- **BAT** — battery voltage of the PH2.0 connector.
- **USB** — VBUS of the USB-C connector (5 V when plugged in).
- **EN** — enable of the 3.3 V regulator, pulled up; pull to GND to disable it.
- **3.3** — regulated 3.3 V output, 500 mA peak.

## 3. Onboard peripheral wiring (vendor diagram)

```
DISPLAY    TFT_I2C_POWER  GPIO21 RTC        BMP280      QMI8658C
           TFT_CS         GPIO7  ADC1_CH6   INT1  GPIO3  INT1  GPIO3
           TFT_DC         GPIO39 CPU        SCL   GPIO41 SCL   GPIO41
           TFT_RESET      GPIO40 CPU        SDA   GPIO42 SDA   GPIO42
           TFT_BACKLIGHT  GPIO45 CPU        VDD   3.3 V  VDD   3.3 V
                                            GND          GND   GND
NEOPIXEL            (data pin not labelled in the diagram)
NEOPIXEL_POWER      (no pin labelled — see conflicts below)
```

Header silk, left → right along the two long edges:

```
RST  3V3  3V3  GND  A0…A5  SCK  MO  MI  RX  TX  DBG   |   BAT  EN  USB  13 12 11 10 9 6 5  SCL  SDA
```

The diagram additionally carries the full ESP32-S3 pin-function annotation of
each header pin (`ADC2_CH7 RTC GPIO18 A0`, `T8 FSPIWP`, `XTAL_32K_P U0RTS`, …),
i.e. it is a re-labelled Adafruit Feather ESP32-S3 TFT pinout drawing.

## 4. Vendor notes on the logic pins

> These logic pins can be used to connect sensors, servos, LEDs, and more. No
> pins are shared, and no pins are "special" bootstrap pins, so you can use any
> of them for input or output, pull-up or pull-down, without worrying. The ESP32
> chip allows for "multiplexing" almost any signal, so you can connect any
> available PWM channel, I2S channel, UART, I2C, or SPI port to any pin.

Taking this literally is a trap — GPIO 0/3/45/46 *are* strapping pins, GPIO
19/20 are USB D−/D+, and GPIO 43/44 are UART0. The "no bootstrap pins" claim is
wrong for this SoC; the measured constraints are in the
[README](../README.md#pin-map).

## 5. Vendor getting-started (Arduino / CircuitPython)

1. **Power** — USB-C cable to the PC. Board boots; the TFT shows the shipped demo.
2. **Battery (optional)** — PH2.0-2P; the CHG LED shows charge state.
3. **Drivers** — vendor says install CP210x or CH340 drivers "depending on the
   chip used". This board has **no USB-serial bridge** — it uses the ESP32-S3's
   native USB. No driver needed on current Windows/Linux/macOS.
4. **Arduino IDE** — add
   `https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json`
   in *Preferences → Additional Board Manager URLs*, install *esp32 by Espressif*,
   select a generic *ESP32S3 Dev Module*.
5. **CircuitPython** — `pip install esptool`, download the ESP32-S3 firmware,
   hold BOOT + tap RST to enter the ROM loader, `esptool.py erase_flash` then
   write the firmware; the board then mounts as `CIRCUITPY`. Native USB stack, so
   BOOT+RST is the only way in (no 1200 bps touch on the ROM loader).
6. **Display** — vendor recommends `Adafruit_GFX` + `Adafruit_ST7789` (Arduino)
   or `displayio` (CircuitPython) for the TFT.
7. **Sensors** — both on I2C; use the BMP280 library and any QMI8658 driver.

Vendor troubleshooting list: board not detected → check cable/driver; upload
fails → correct board + port, or BOOT+RST; display blank → check init/libraries;
sensor data missing → check I2C address; fast-blinking CHG LED → no battery.

## 6. Conflicts with the vendor doc

Everything here is measured on the actual board; details and evidence in the
[README](../README.md#known-quirks--gotchas).

| Vendor claim | Measured on this clone |
|---|---|
| BMP280/QMI8658 `INT1` on GPIO 3 | INT1 goes to the I2C SMBA (alert) line, not to any GPIO — see [QMI8658 at 0x7E](../README.md#known-quirks--gotchas) |
| `NEOPIXEL_POWER` pin exists | Pin (`GPIO34` on the Adafruit original) is unconnected; the WS2812 sits on permanent 3.3 V |
| `TFT_I2C_POWER` (GPIO21) gates the display/I2C rail | GPIO21 is wired to the **TFT reset** line instead; it resets the ST7789 but cuts no power |
| 2 MB PSRAM available by default | PSRAM is in-package (2 MB QSPI/quad, not octal) but only enabled when the build requests it; this sketch does not need it (see README, Flash / RAM) |
| "No bootstrap pins" | GPIO 0/3/45/46 are strapping pins, 19/20 are USB, 43/44 are UART0 |
| CP210x/CH340 driver needed | No USB-serial bridge on the board at all |
| Adafruit Feather TFT header block (`GPIO38 CS`, `39 DC`, `40 RST`, `41 BL`, `42 INT`, `43 SDA`, `44 SCL`, `45 VCC`, `46 GND`) | Copied from the Adafruit schematic; not the wiring of this board — the real display wiring is `CS=7 DC=39 RST=40 BL=45`, I2C `SDA=42 SCL=41` |

---

## 7. Firmware shipped on the board

The factory firmware was dumped from a fresh board; it is in
[`../firmware_backup/`](../firmware_backup/) together with restore commands and
the analysis output. It is third-party binary code (rights with TENSTAR, built on
Arduino-ESP32 core + ESP-IDF v4.4.5) kept only to restore the delivery state.
