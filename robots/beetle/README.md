# Beetle robot

Code for the 3D-printed, eight-legged beetle. The robot makes its own Wi-Fi
network, and its phone controls are a web page, so there is no app to install.

## Wiring

Left and right are the robot's own.

| From | To |
|---|---|
| Feather 5, 6 | Driver AIN1, AIN2 (right motor) |
| Feather 9, 10 | Driver BIN1, BIN2 (left motor) |
| Feather 11, 12 | One LED each, through its own resistor (100 to 220 ohm) |
| Feather 3V | Driver SLP or EEP, if it has that pin |
| 4 x AA plus | Driver VM only |
| 4 x AA minus | Driver GND, Feather GND and both LED short legs |
| LiPo | Feather battery socket only. Check its polarity first |

Never join the LiPo's plus wire to the AA plus wire.

## Put the code on the Feather

1. Install the [Arduino IDE](https://www.arduino.cc/en/software).
2. In Boards Manager, install **esp32 by Espressif Systems**.
3. Open `beetle.ino`. Keep `page.h` in the same folder, named `beetle`.
4. Change `WIFI_PASSWORD` to your own, with at least 8 characters.
5. Plug in the Feather with a USB-C data cable. Pick the board
   **Adafruit Feather ESP32-S3** version printed on the back of yours
   (**2MB PSRAM** or **No PSRAM**), and its port.
6. Press Upload.

If the port is missing, hold BOOT, tap RESET, then let go of BOOT.

## Drive it

1. For the first test, hold the robot up so its legs are off the table.
2. Switch on the AA holder, and join the `Beetle` Wi-Fi network on your phone.
   If the phone says there is no internet, stay connected.
3. Open `http://192.168.4.1`.
4. Drag the stick to walk, and let go to stop. The robot is also meant to stop
   about half a second after it loses the phone.

If one side walks backward, change its `FLIP_` setting to `true` and upload again.
