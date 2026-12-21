import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bflb_mcu_tool"))

from libs import bflb_interface_uart  # noqa: E402

from bl702_usb import MAC, Bl702UsbHelper, Bl702UsbRom, SimUsbSerial  # noqa: E402


def command(cmd_id, payload=b""):
    length = len(payload).to_bytes(2, "little")
    checksum = (sum(length) + sum(payload)) & 0xFF
    return bytes([cmd_id, checksum]) + length + payload


class UsbHelperTest(unittest.TestCase):
    def connect(self, baudrate, device_class=Bl702UsbHelper, boot_load=False):
        device = device_class()
        link = SimUsbSerial(device)
        patcher = mock.patch.object(bflb_interface_uart, "comports", link.comports)
        patcher.start()
        self.addCleanup(patcher.stop)
        port = bflb_interface_uart.BflbUartPort()
        port._ser = link
        port._device = link.name.upper()
        port._baudrate = baudrate
        port._chiptype = "bl702"
        port._chipname = "bl702"
        port._602a0_dln_fix = False
        self.assertEqual(port.if_shakehand(boot_load=boot_load), "OK")
        return port, device

    def read_mac(self, port):
        port.if_write(command(0x42))
        return port.if_deal_response()

    def test_handshake_then_command_at_115200(self):
        port, device = self.connect(115200)
        self.assertEqual(self.read_mac(port), ("OK", MAC))

    def test_sync_leaves_nothing_queued_at_2000000(self):
        port, device = self.connect(2000000)
        self.assertEqual(self.read_mac(port), ("OK", MAC))
        self.assertEqual(device.replies, b"")

    def test_write_is_drained_before_the_ack_is_read(self):
        port, device = self.connect(115200)
        flash_write = command(0x31, (0x2000).to_bytes(4, "little") + bytes(range(256)) * 8)
        self.assertEqual(len(flash_write), 2056)
        port.if_write(flash_write)
        self.assertEqual(port.if_deal_ack(), "OK")
        self.assertEqual(device.commands[-1], flash_write)

    def test_rom_handshake_at_2000000(self):
        port, device = self.connect(2000000, Bl702UsbRom, boot_load=True)
        port.if_write(command(0x10))
        self.assertEqual(port.if_deal_response(), ("OK", Bl702UsbRom.BOOT_INFO))


if __name__ == "__main__":
    unittest.main()
