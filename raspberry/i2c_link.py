"""Liaison I2C avec l'Arduino. Doit rester identique à arduino/f1_slave/protocol.h."""
import struct
import time
from dataclasses import dataclass

ADDRESS = 0x08
CMD_RESET, CMD_START_GAME, CMD_SHOW = 0x01, 0x10, 0x20
REG_STATUS, REG_PLAYER, REG_RESULT = 0x40, 0x41, 0x42
STATUS_LEN, PLAYER_LEN, RESULT_LEN = 3, 7, 12
ST_WAIT_BADGE, ST_CHOOSE_MODE, ST_READY, ST_PREPARING, ST_RUNNING, ST_DONE = range(6)
START_F1, CORNER, FLAGS, TRACK = 1, 2, 3, 4
TRAINING, COMPETITION = 0, 1
FALSE_START, TIMEOUT, NOT_IMPLEMENTED = 0x01, 0x02, 0x04


def checksum(data):
    x = 0
    for b in data:
        x ^= b
    return x


def seal(data):
    return bytes(data) + bytes([checksum(data)])


@dataclass
class Result:
    seq: int
    game: int
    flags: int
    time_ms: int
    delay_ms: int
    hits: int
    errors: int
    precision: int


class SMBus:
    """Accès au bus réel (/dev/i2c-1)."""

    def __init__(self, bus=1):
        from smbus2 import SMBus as Bus, i2c_msg
        self.bus, self.msg = Bus(bus), i2c_msg

    def write(self, data):
        self.bus.i2c_rdwr(self.msg.write(ADDRESS, data))

    def read(self, register, length):
        w, r = self.msg.write(ADDRESS, [register]), self.msg.read(ADDRESS, length)
        self.bus.i2c_rdwr(w, r)
        return bytes(r)


class Arduino:
    def __init__(self, bus, retries=3):
        self.bus, self.retries, self.seq = bus, retries, 0

    def _read(self, register, length):
        for _ in range(self.retries):
            try:
                frame = self.bus.read(register, length)
                if checksum(frame[:-1]) == frame[-1]:
                    return frame[:-1]
            except OSError:
                pass
            time.sleep(0.01)
        raise IOError(f"lecture I2C impossible (registre {register:#x})")

    def status(self):
        state, seq = self._read(REG_STATUS, STATUS_LEN)
        return state, seq

    def player(self):
        data = self._read(REG_PLAYER, PLAYER_LEN)
        return data[:5].hex(), data[5]

    def reset(self):
        self.bus.write(seal([CMD_RESET]))

    def show(self, value, color=0, sound=0):
        self.bus.write(seal(struct.pack("<BHBB", CMD_SHOW, value, color, sound)))

    def play(self, game, level, delay_min=10, delay_max=20, limit_10ms=200, timeout=30.0, poll=0.05):
        """Lance une manche et attend son résultat."""
        self.seq = (self.seq + 1) % 256
        self.bus.write(seal(struct.pack("<BBBBBBH", CMD_START_GAME, self.seq, game, level,
                                        delay_min, delay_max, limit_10ms)))
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            state, seq = self.status()
            if state == ST_DONE and seq == self.seq:
                d = self._read(REG_RESULT, RESULT_LEN)
                return Result(*struct.unpack("<BBBHHBBB", d[1:]))
            time.sleep(poll)
        raise TimeoutError("l'Arduino n'a pas rendu de résultat")
