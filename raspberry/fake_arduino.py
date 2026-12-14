"""Arduino simulé : permet de développer la Pi sans matériel (f1_core.py --sim)."""
import random
import struct

import i2c_link as link


class FakeBus:
    def __init__(self, mode=link.COMPETITION, seed=None):
        self.rng, self.mode = random.Random(seed), mode
        self.state, self.seq, self.result = link.ST_READY, 0, bytes(11)

    def write(self, data):
        assert link.checksum(data[:-1]) == data[-1]
        if data[0] == link.CMD_RESET:
            self.state = link.ST_WAIT_BADGE
        elif data[0] == link.CMD_START_GAME:
            _, self.seq, game, _, dmin, dmax, _ = struct.unpack("<BBBBBBH", data[:-1])
            done = game == link.START_F1
            flags = 0 if done else link.NOT_IMPLEMENTED
            time_ms = self.rng.randint(220, 380) if done else 0
            self.result = struct.pack("<BBBBHHBBB", link.ST_DONE, self.seq, game, flags, time_ms,
                                      self.rng.randint(dmin, dmax) * 100, int(done), 0, 0)
            self.state = link.ST_DONE

    def read(self, register, length):
        if register == link.REG_STATUS:
            return link.seal([self.state, self.seq])
        if register == link.REG_PLAYER:
            return link.seal(bytes.fromhex("0a1b2c3d4e") + bytes([self.mode]))
        return link.seal(self.result)
