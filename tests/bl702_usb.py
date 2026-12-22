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

Bl702UsbRom is the boot ROM's USB port, for which no code is available. Its rules are the
ones measured on a BL702 over macOS (rom-probe-1.log, times in ms):

- Handshake mode: 4 bytes of 0x55 at the head are consumed and answered OK; any further
  sync bytes stay queued (plain 4: confirm OK at 15750; plain 8..63 and first-63: the
  next command gets FL0102, 1215, 19760, follow-34 at 111100).
- Handshake mode: a whole command at the head is consumed without a reply (every
  state-probe); a header whose length is still incomplete keeps collecting, so syncs
  after bflb's 22-byte reset request get no OK (reset-req 34 at 161982, 63 at 163342).
- Command mode: a header longer than a command can be is answered FL0102 when the next
  data arrives, and the queue is dropped (follow-34: FL0102, then confirm OK at 111700).

Not modelled because the log does not explain it: syncs of 64, 65 and 600 bytes leaving
nothing queued, the ROM recovering after 85 or more bytes behind a reset request
(163344, 167218), and the 2.5 s idle return to handshake mode.

The link is the adversary: it delivers the first packet of each write at once and the rest
only when the host writes again or drains (flush). A correct host works with this link;
a host that relies on the link delivering a whole write before the device acts does not.
"""

import serial

USB_PACKET = 64
RING_SIZE = 3072
SYNC = b"\x55\x55\x55\x55"
FL0103 = b"FL\x03\x01"
FL0102 = b"FL\x02\x01"
MAX_COMMAND_LEN = 0x2404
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


class Bl702UsbRom(object):
    BOOT_INFO = bytes.fromhex("0100020700000000931d04002d0004040000abd2121017a8")

    def __init__(self):
        self.ring = bytearray()
        self.replies = bytearray()
        self.handshaking = True
        self.commands = []

    def accept(self, packet):
        self.ring += packet
        if self.handshaking:
            self._handshake()
        else:
            self._command()
        return True

    def elapse(self):
        pass

    def _header_length(self):
        return self.ring[2] | (self.ring[3] << 8)

    def _handshake(self):
        while self.handshaking and len(self.ring) >= 4:
            if bytes(self.ring[:4]) == SYNC:
                del self.ring[:4]
                self.replies += b"OK"
                self.handshaking = False
                return
            length = self._header_length()
            if len(self.ring) < length + 4:
                return
            del self.ring[: length + 4]

    def _command(self):
        while len(self.ring) >= 4:
            length = self._header_length()
            if length > MAX_COMMAND_LEN:
                self.ring.clear()
                self.replies += FL0102
                return
            if len(self.ring) < length + 4:
                return
            command = bytes(self.ring[: length + 4])
            del self.ring[: length + 4]
            self.commands.append(command)
            if command[0] == 0x10:
                self.replies += b"OK" + len(self.BOOT_INFO).to_bytes(2, "little") + self.BOOT_INFO
            else:
                self.replies += b"OK"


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
