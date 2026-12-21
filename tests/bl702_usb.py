"""Simulated BL702 eflash_loader on its USB CDC port, for tests that need no hardware.

The device model follows chips/bl702/eflash_loader/eflash_loader.elf:

- USB OUT packets (up to 64 bytes) go whole into a 3072-byte command ring
  (usb_cmd_rb_mem). A packet that does not fit is never read, and the OUT endpoint is
  never made ready again, so the host cannot send anything more.
- Handshake (bflb_eflash_loader_usb_handshake_poll): once 4 bytes are in the ring and all
  are 0x55, pop them, wait 12 ms, reset the ring and answer "OK". Any other 4 bytes reset
  the ring.
- Commands (bflb_eflash_loader_usb_recv): 4 bytes of 0x55 at the head of the ring are
  popped and handed to the command loop as a 4-byte command, whose checksum fails, so the
  device answers "FL" 03 01. Otherwise the header gives the length, and once the whole
  command is in the ring it is popped and the ring is reset.

Bl702UsbRom is the boot ROM's USB port, for which no code is available. It differs from
the loader in one observed way: it takes OUT data per transfer, so bytes that end in a
full 64-byte packet wait until a short packet ends the transfer. On a BL702 over macOS
the ROM answered a 34-byte or a 600-byte sync but never a 64-byte one; its OK came only
when the next write (the 22-byte reset request) ended the transfer.

The link is the adversary: it delivers the first packet of each write at once and the rest
only when the host writes again or drains (flush). A correct host works with this link;
a host that relies on the link delivering a whole write before the device acts does not.
"""

import serial

USB_PACKET = 64
RING_SIZE = 3072
SYNC = b"\x55\x55\x55\x55"
FL0103 = b"FL\x03\x01"
MAC = bytes.fromhex("a8171012d2ab0000")


class Bl702UsbHelper(object):
    def __init__(self):
        self.ring = bytearray()
        self.replies = bytearray()
        self.handshaking = True
        self.delaying = False
        self.stalled = False
        self.commands = []

    def accept(self, packet):
        if self.stalled or len(self.ring) + len(packet) > RING_SIZE:
            self.stalled = True
            return False
        self.ring += packet
        self._run()
        return True

    def elapse(self):
        if self.delaying:
            self.delaying = False
            self.ring.clear()
            self.replies += b"OK"
            self.handshaking = False
        self._run()

    def _run(self):
        while not self.delaying and len(self.ring) >= 4:
            if self.handshaking:
                if bytes(self.ring[:4]) != SYNC:
                    self.ring.clear()
                    return
                del self.ring[:4]
                self.delaying = True
                return
            if bytes(self.ring[:4]) == SYNC:
                del self.ring[:4]
                self.replies += FL0103
                continue
            length = self.ring[2] | (self.ring[3] << 8)
            if len(self.ring) < length + 4:
                return
            command = bytes(self.ring[: length + 4])
            self.ring.clear()
            self._process(command)

    def _process(self, command):
        checksum = command[1]
        if checksum != 0 and (sum(command[2:]) & 0xFF) != checksum:
            self.replies += FL0103
            return
        self.commands.append(command)
        if command[0] == 0x42:
            self.replies += b"OK" + len(MAC).to_bytes(2, "little") + MAC
        else:
            self.replies += b"OK"


class Bl702UsbRom(Bl702UsbHelper):
    BOOT_INFO = bytes.fromhex("0100020700000000931d04002d0004040000abd2121017a8")

    def __init__(self):
        super(Bl702UsbRom, self).__init__()
        self.transfer = bytearray()

    def accept(self, packet):
        self.transfer += packet
        if len(packet) == USB_PACKET:
            return True
        transfer = bytes(self.transfer)
        self.transfer.clear()
        return super(Bl702UsbRom, self).accept(transfer)

    def _process(self, command):
        if command[0] == 0x10:
            self.commands.append(command)
            self.replies += b"OK" + len(self.BOOT_INFO).to_bytes(2, "little") + self.BOOT_INFO
        else:
            super(Bl702UsbRom, self)._process(command)


class SimUsbSerial(object):
    """The parts of serial.Serial that BflbUartPort uses, wired to a Bl702UsbHelper."""

    name = "/dev/cu.usbmodemSIM"
    hwid = "USB VID:PID=FFFF:FFFF SER=SIM"

    def __init__(self, device):
        self.device = device
        self.held = []
        self.timeout = 2.0
        self.writeTimeout = 3
        self.baudrate = 115200

    def comports(self):
        return [(self.name, "Bouffalo CDC", self.hwid)]

    def _deliver_held(self):
        while self.held:
            if not self.device.accept(self.held[0]):
                raise serial.SerialTimeoutException("Write timeout")
            self.held.pop(0)

    def write(self, data):
        self._deliver_held()
        data = bytes(data)
        packets = [data[i : i + USB_PACKET] for i in range(0, len(data), USB_PACKET)]
        if packets:
            self.held = packets[1:]
            if not self.device.accept(packets[0]):
                self.held = packets
                raise serial.SerialTimeoutException("Write timeout")
        return len(data)

    def flush(self):
        self._deliver_held()

    @property
    def in_waiting(self):
        return len(self.device.replies)

    def read(self, size=1):
        self.device.elapse()
        data = bytes(self.device.replies[:size])
        del self.device.replies[:size]
        return data

    def read_all(self):
        self.device.elapse()
        data = bytes(self.device.replies)
        del self.device.replies[:]
        return data

    def flushInput(self):
        del self.device.replies[:]

    def setDTR(self, value):
        pass

    def setRTS(self, value):
        pass
