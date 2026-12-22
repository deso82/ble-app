#!/usr/bin/env python3
"""BLE Chat relay for Raspberry Pi (BlueZ over D-Bus).

Every packet written to RX is notified on TX to all subscribed phones;
the web app drops its own packets by sender ID.
"""
import asyncio

from dbus_next import BusType, Variant
from dbus_next.aio import MessageBus
from dbus_next.service import PropertyAccess, ServiceInterface, dbus_property, method

SVC = '6e400001-b5a3-f393-e0a9-e50e24dcca9e'
RX = '6e400002-b5a3-f393-e0a9-e50e24dcca9e'
TX = '6e400003-b5a3-f393-e0a9-e50e24dcca9e'
ROOT = '/ble/relay'
ADAPTER = '/org/bluez/hci0'


class Service(ServiceInterface):
    def __init__(self):
        super().__init__('org.bluez.GattService1')

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> 's':
        return SVC

    @dbus_property(PropertyAccess.READ)
    def Primary(self) -> 'b':
        return True


class Characteristic(ServiceInterface):
    def __init__(self, uuid, flags):
        super().__init__('org.bluez.GattCharacteristic1')
        self.uuid, self.flags, self.value = uuid, flags, b''

    @dbus_property(PropertyAccess.READ)
    def UUID(self) -> 's':
        return self.uuid

    @dbus_property(PropertyAccess.READ)
    def Service(self) -> 'o':
        return ROOT + '/service'

    @dbus_property(PropertyAccess.READ)
    def Flags(self) -> 'as':
        return self.flags

    @dbus_property(PropertyAccess.READ)
    def Value(self) -> 'ay':
        return self.value

    def notify(self, value):
        self.value = value
        self.emit_properties_changed({'Value': value})


class Rx(Characteristic):
    def __init__(self, tx):
        super().__init__(RX, ['write'])
        self.tx = tx

    @method()
    def WriteValue(self, value: 'ay', options: 'a{sv}'):
        self.tx.notify(bytes(value))


class Tx(Characteristic):
    def __init__(self):
        super().__init__(TX, ['notify'])

    # BlueZ tracks subscribers itself and sends each change to all of them.
    @method()
    def StartNotify(self):
        pass

    @method()
    def StopNotify(self):
        pass


class Advertisement(ServiceInterface):
    def __init__(self):
        super().__init__('org.bluez.LEAdvertisement1')

    @dbus_property(PropertyAccess.READ)
    def Type(self) -> 's':
        return 'peripheral'

    @dbus_property(PropertyAccess.READ)
    def ServiceUUIDs(self) -> 'as':
        return [SVC]  # the web app filters on this

    @dbus_property(PropertyAccess.READ)
    def LocalName(self) -> 's':
        return 'BLE Chat'

    @method()
    def Release(self):
        pass


async def main():
    bus = await MessageBus(bus_type=BusType.SYSTEM).connect()
    tx = Tx()
    bus.export(ROOT + '/service', Service())
    bus.export(ROOT + '/service/rx', Rx(tx))
    bus.export(ROOT + '/service/tx', tx)
    bus.export(ROOT + '/advertisement', Advertisement())

    intro = await bus.introspect('org.bluez', ADAPTER)
    adapter = bus.get_proxy_object('org.bluez', ADAPTER, intro)
    await adapter.get_interface('org.freedesktop.DBus.Properties').call_set(
        'org.bluez.Adapter1', 'Powered', Variant('b', True))
    await adapter.get_interface('org.bluez.GattManager1').call_register_application(ROOT, {})
    await adapter.get_interface('org.bluez.LEAdvertisingManager1').call_register_advertisement(
        ROOT + '/advertisement', {})
    print('Relay running: pick "BLE Chat" in the web app', flush=True)
    await bus.wait_for_disconnect()


if __name__ == '__main__':
    asyncio.run(main())
