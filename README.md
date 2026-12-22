# ble-app
Bluetooth app to communicate between phones


Web app: https://deso82.github.io/ble-app/

Chat over local Wi-Fi (WebRTC). No relay or internet needed after the first visit.

1. Put all phones on the same Wi-Fi or one phone's hotspot.
2. One phone taps **Host**, another taps **Join** and scans the host's QR.
3. The host taps **Scan reply** and scans the guest's QR.

Repeat for each guest. Guest and office networks that isolate devices won't work.

## Bluetooth version

`ble.html` (https://deso82.github.io/ble-app/ble.html, Chrome or Edge) needs one of the relays below.

## Raspberry Pi relay

On Raspberry Pi OS, in a clone of this repo:

```sh
sudo apt install python3-dbus-next
sudo python3 relay/relay.py
```

Keep it running, open the web app on each phone, tap **Connect** and pick **BLE Chat**.

## ESP32 relay (alternative)

1. In Arduino IDE, install the **esp32** board package and the **NimBLE-Arduino** library (2.x).
2. Open `relay/relay.ino`, select your board and upload.
3. On each phone, open the web app, tap **Connect** and pick **BLE Chat**.

Up to 3 phones at once by default.
