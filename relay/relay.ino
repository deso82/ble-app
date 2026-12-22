// BLE Chat relay for ESP32. Requires the NimBLE-Arduino library (2.x).
// Every packet written to RX is notified on TX to all subscribed phones;
// the web app drops its own packets by sender ID.
#include <NimBLEDevice.h>

#define SVC "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define RX  "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
#define TX  "6e400003-b5a3-f393-e0a9-e50e24dcca9e"

static NimBLECharacteristic *tx;

class ServerEvents : public NimBLEServerCallbacks {
  // Advertising stops on each connection; restart it so more phones can join.
  void onConnect(NimBLEServer *server, NimBLEConnInfo &info) override {
    NimBLEDevice::startAdvertising();
  }
  void onDisconnect(NimBLEServer *server, NimBLEConnInfo &info, int reason) override {
    NimBLEDevice::startAdvertising();
  }
} serverEvents;

class RxEvents : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *rx, NimBLEConnInfo &info) override {
    NimBLEAttValue v = rx->getValue();
    tx->notify(v.data(), v.size());
  }
} rxEvents;

void setup() {
  NimBLEDevice::init("BLE Chat");
  NimBLEServer *server = NimBLEDevice::createServer();
  server->setCallbacks(&serverEvents, false);

  NimBLEService *service = server->createService(SVC);
  service->createCharacteristic(RX, NIMBLE_PROPERTY::WRITE)->setCallbacks(&rxEvents);
  tx = service->createCharacteristic(TX, NIMBLE_PROPERTY::NOTIFY);
  service->start();

  NimBLEAdvertising *adv = NimBLEDevice::getAdvertising();
  adv->addServiceUUID(SVC);      // the web app filters on this
  adv->enableScanResponse(true); // room for the name
  adv->setName("BLE Chat");
  adv->start();
}

void loop() {
  delay(1000);
}
