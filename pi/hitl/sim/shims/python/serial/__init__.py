"""The part of pyserial that mesh_serial_bridge.py uses, on the simulated lamp's console
(HITL_PYRITE_USJ_PORT: its scenario's `bridge: rfc2217:`). Opening it never resets the chip."""

import array
import fcntl
import os
import socket
import termios


class SerialException(OSError):
    pass


class Serial:
    rts = dtr = False  # the bridge drops both; a reset goes through hitl-monitor --reset

    def __init__(self, port=None, baudrate=9600, timeout=None):
        self._s = socket.create_connection(("127.0.0.1", int(os.environ["HITL_PYRITE_USJ_PORT"])))
        self._s.settimeout(timeout)

    @property
    def in_waiting(self) -> int:
        n = array.array("i", [0])
        fcntl.ioctl(self._s, termios.FIONREAD, n)
        return n[0]

    def read(self, size: int = 1) -> bytes:
        """Up to `size` bytes, b"" on a timeout."""
        try:
            data = self._s.recv(size)
        except TimeoutError:
            return b""
        if not data:
            raise SerialException("the simulator closed the console")
        return data.replace(b"\xff\xff", b"\xff")  # telnet doubles 0xff; the console is text

    def write(self, data: bytes) -> None:
        self._s.sendall(data.replace(b"\xff", b"\xff\xff"))

    def flush(self) -> None:
        pass

    def close(self) -> None:
        self._s.close()
