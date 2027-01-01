#!/usr/bin/env python3
"""Habla con unos Redmi Buds 3 Pro por RFCOMM y devuelve JSON.

Uso:  buds.py status
      buds.py set <ajuste> <valor>

Protocolo y autenticacion portados de Gadgetbridge (AGPL-3.0),
Copyright (C) 2024 Jonathan Gobbo.
"""
import errno
import json
import os
import re
import socket
import subprocess
import sys
import time

DEVICE_NAME = "Redmi Buds 3 Pro"
DEFAULT_CHANNEL = 24
HEADER = b"\xfe\xdc\xba"
REQUEST = 0x40  # bit que distingue peticiones de respuestas

OP_INFO, OP_ANC, OP_RUN_INFO, OP_REPORT = 0x02, 0x08, 0x09, 0x0E
OP_CHALLENGE, OP_CONFIRM = 0x50, 0x51
OP_SET, OP_GET, OP_NOTIFY = 0xF2, 0xF3, 0xF4

MODES = {"off": 0, "anc": 1, "transparency": 2}
ANC_LEVELS = {"balanced": 0, "light": 1, "deep": 2, "adaptive": 3}
TRANSPARENCY = {"regular": 0, "voice": 1}
EQ = {"standard": 0x00, "treble": 0x06, "bass": 0x05, "voice": 0x01}
TAP = {"play_pause": 1, "previous": 2, "next": 3, "volume_up": 4, "volume_down": 5, "none": 8}
LONG = {"assistant": 0, "sound_mode": 6, "none": 8}
ONOFF = {"on": 1, "off": 0}
GESTURES = {"double": (1, TAP), "triple": (2, TAP), "long": (3, LONG)}


class BudsError(Exception):
    def __init__(self, reason, detail=""):
        super().__init__(detail or reason)
        self.reason = reason


# --- autenticacion (variante Bluetooth de SAFER+, 8 rondas) -----------------

SEQ = bytes.fromhex("11223333221111223333221111223333")
COEF = [[int(n) for n in row.split(",")] for row in """
2,1,1,1,4,2,1,1,2,2,4,2,4,4,16,8
2,1,1,1,4,2,1,1,1,1,2,1,2,2,8,4
1,1,4,2,2,2,4,2,16,8,4,4,2,1,1,1
1,1,4,2,1,1,2,1,8,4,2,2,2,1,1,1
16,8,2,2,4,2,4,4,1,1,4,2,1,1,2,1
8,4,1,1,2,1,2,2,1,1,4,2,1,1,2,1
2,2,4,2,4,4,16,8,2,1,1,1,4,2,1,1
1,1,2,1,2,2,8,4,2,1,1,1,4,2,1,1
4,2,4,4,16,8,2,2,1,1,2,1,1,1,4,2
2,1,2,2,8,4,1,1,1,1,2,1,1,1,4,2
4,4,16,8,1,1,2,1,4,2,1,1,4,2,2,2
2,2,8,4,1,1,2,1,4,2,1,1,2,1,1,1
1,1,2,1,1,1,4,2,4,4,16,8,2,2,4,2
1,1,2,1,1,1,4,2,2,2,8,4,1,1,2,1
4,2,1,1,2,1,1,1,4,2,2,2,16,8,4,4
4,2,1,1,2,1,1,1,2,1,1,1,8,4,2,2
""".split()]
BIAS = [[pow(45, pow(45, 17 * (i + 2) + j + 1, 257), 257) & 0xFF for j in range(16)] for i in range(16)]
EXP = [pow(45, i, 257) & 0xFF for i in range(256)]
LOG = [0] * 256
LOG[0] = 128
for _i in range(1, 256):
    if pow(45, _i, 257) != 256:
        LOG[pow(45, _i, 257)] = _i


def challenge_response(challenge):
    def xor_at(i):
        return (0x9999 >> i) & 1

    def mix(a, b, flip=False):
        return [a[i] ^ b[i] if bool(xor_at(i)) != flip else (a[i] + b[i]) & 0xFF for i in range(16)]

    key = list(challenge)
    key[15] ^= 6
    keys, check = [key], 0
    for b in key:
        check ^= b
    register = key + [check]
    for n in range(1, 17):
        register = [((b >> 5) | (b << 3)) & 0xFF for b in register]
        keys.append([(register[(n + i) % 17] + BIAS[n - 1][i]) & 0xFF for i in range(16)])

    c = list(SEQ)
    for r in range(8):
        if r == 2:
            c = mix(c, SEQ)
        c = mix(c, keys[2 * r])
        c = [EXP[v] if xor_at(i) else LOG[v] for i, v in enumerate(c)]
        c = mix(c, keys[2 * r + 1], flip=True)
        c = [sum(COEF[i][j] * c[j] for j in range(16)) & 0xFF for i in range(16)]
    return bytes(mix(c, keys[16]))


# --- protocolo --------------------------------------------------------------

def encode(kind, op, seq, payload):
    body = (b"" if kind & REQUEST else b"\x00") + bytes([seq]) + payload
    return HEADER + bytes([kind, op]) + len(body).to_bytes(2, "big") + body + b"\xef"


def fields(payload):
    """Separa una lista longitud-indice-valor en {indice: valor}."""
    out, i = {}, 0
    while i + 1 < len(payload) and payload[i]:
        out[payload[i + 1]] = payload[i + 2:i + 1 + payload[i]]
        i += payload[i] + 1
    return out


class Buds:
    def __init__(self, mac):
        self.seq, self.buf = 0, b""
        self.sock = self._connect(mac)
        try:
            self._request(OP_CHALLENGE, b"\x01" + os.urandom(16))
            self._wait(lambda kind, op, _: op == OP_CONFIRM and kind & REQUEST)
        except BaseException:
            self.sock.close()
            raise

    @staticmethod
    def _connect(mac):
        def attempt(channel):
            sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
            sock.settimeout(5)
            try:
                sock.connect((mac, channel))
                return sock
            except BaseException:
                sock.close()
                raise
        channel, deadline = DEFAULT_CHANNEL, time.monotonic() + 6
        while True:
            try:
                return attempt(channel)
            except ConnectionRefusedError:  # otro firmware puede usar otro canal
                if channel != DEFAULT_CHANNEL:
                    raise
                channel = find_channel(mac)
            except OSError as e:
                # Solo admiten una conexion de control: se espera a que acabe la otra.
                if e.errno != errno.EBUSY or time.monotonic() > deadline:
                    raise
                time.sleep(0.25)

    def close(self):
        self.sock.close()

    def _request(self, op, payload):
        self.sock.sendall(encode(0xC4, op, self.seq & 0xFF, payload))
        self.seq += 1

    def _next(self, deadline):
        while True:
            start = self.buf.find(HEADER)
            if start >= 0 and len(self.buf) >= start + 7:
                size = int.from_bytes(self.buf[start + 5:start + 7], "big")
                end = start + 8 + size
                if len(self.buf) >= end:
                    kind, op = self.buf[start + 3], self.buf[start + 4]
                    body, self.buf = self.buf[start + 7:end - 1], self.buf[end:]
                    return kind, op, body
            left = deadline - time.monotonic()
            if left <= 0:
                raise BudsError("no_response")
            self.sock.settimeout(left)
            try:
                data = self.sock.recv(1024)
            except socket.timeout:
                raise BudsError("no_response") from None
            if not data:
                raise BudsError("no_response", "conexion cerrada")
            self.buf += data

    def _wait(self, wanted, seconds=4):
        deadline = time.monotonic() + seconds
        while True:
            kind, op, body = self._next(deadline)
            if kind & REQUEST:
                seq, payload = body[0], body[1:]
                if op == OP_CHALLENGE:
                    self.sock.sendall(encode(0x04, op, seq, b"\x01" + challenge_response(payload[1:17])))
                elif op == OP_CONFIRM:
                    self.sock.sendall(encode(0x04, op, seq, b"\x01"))
                elif op in (OP_REPORT, OP_NOTIFY):
                    self.sock.sendall(encode(0x04, op, seq, b""))
            else:
                payload = body[2:]
                if op == OP_CHALLENGE:
                    self._request(OP_CONFIRM, b"\x01\x00")
            if wanted(kind, op, payload):
                if not kind & REQUEST and body[0]:
                    raise BudsError("rejected", "codigo %d" % body[0])
                return payload

    def ask(self, op, payload, check=lambda p: True):
        self._request(op, payload)
        return self._wait(lambda kind, got, p: got == op and not kind & REQUEST and check(p))

    def config(self, code):
        return self.ask(OP_GET, bytes([0, code]), lambda p: len(p) > 3 and p[2] == code)[3:]

    def status(self):
        battery = fields(self.ask(OP_INFO, b"\xff" * 4)).get(7, b"\xff\xff\xff")
        run = fields(self.ask(OP_RUN_INFO, b"\xff" * 4))
        effect, taps = self.config(0x0B), self.config(0x02)
        mode = name_of(MODES, run[0x09][0])
        taps = {taps[i]: taps[i + 1:i + 3] for i in range(0, len(taps) - 2, 3)}
        out = {
            "connected": True,
            "battery": {
                side: None if raw == 0xFF else {"level": raw & 0x7F, "charging": bool(raw & 0x80)}
                for side, raw in zip(("left", "right", "case"), battery)
            },
            "mode": mode,
            # Los auriculares solo informan del nivel del modo que esta activo.
            "anc_level": name_of(ANC_LEVELS, effect[1]) if effect[0] == 1 else None,
            "transparency_type": name_of(TRANSPARENCY, effect[1]) if effect[0] == 2 else None,
            "eq": name_of(EQ, self.config(0x07)[0]),
            "wear_detection": "on" if run[0x0A][0] == 0 else "off",
            "dual_connection": name_of(ONOFF, self.config(0x04)[0]),
            "auto_answer": name_of(ONOFF, self.config(0x03)[0]),
        }
        for gesture, (code, actions) in GESTURES.items():
            left, right = taps.get(code, (None, None))
            out[gesture + "_left"] = name_of(actions, left)
            out[gesture + "_right"] = name_of(actions, right)
        return out

    def set(self, key, value):
        op, payload = command(key, value)
        self.ask(op, payload)
        # El cambio tarda un instante en reflejarse: se relee hasta verlo.
        for _ in range(6):
            time.sleep(0.2)
            status = self.status()
            if status.get(key) == value:
                return status
        status["error"] = "not_applied"
        return status


def name_of(table, code):
    return next((name for name, c in table.items() if c == code), None)


def command(key, value):
    """Traduce un ajuste a su orden. Rechaza todo lo que no este en las tablas."""
    try:
        if key == "mode":
            return OP_ANC, bytes([2, 4, MODES[value]])
        if key == "wear_detection":
            return OP_ANC, bytes([2, 6, 1 - ONOFF[value]])
        if key == "anc_level":
            return OP_SET, bytes([4, 0, 0x0B, 1, ANC_LEVELS[value]])
        if key == "transparency_type":
            return OP_SET, bytes([4, 0, 0x0B, 2, TRANSPARENCY[value]])
        if key == "eq":
            return OP_SET, bytes([3, 0, 0x07, EQ[value]])
        if key == "dual_connection":
            return OP_SET, bytes([3, 0, 0x04, ONOFF[value]])
        if key == "auto_answer":
            return OP_SET, bytes([3, 0, 0x03, ONOFF[value]])
        gesture, _, side = key.partition("_")
        if gesture in GESTURES and side in ("left", "right"):
            code, actions = GESTURES[gesture]
            pair = (actions[value], 0xFF) if side == "left" else (0xFF, actions[value])
            return OP_SET, bytes([5, 0, 0x02, code, *pair])
    except KeyError:
        pass
    raise BudsError("bad_request", "%s=%s" % (key, value))


# --- sistema ----------------------------------------------------------------

def run(*args, timeout=8):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL).stdout


def find_device():
    paired = False
    for mac in re.findall(r"^Device ([0-9A-F:]{17}) ", run("bluetoothctl", "devices"), re.M):
        info = run("bluetoothctl", "info", mac)
        if re.search(r"^\s*Name: %s\s*$" % re.escape(DEVICE_NAME), info, re.M):
            paired = True
            if "Connected: yes" in info:
                return mac
    raise BudsError("not_connected" if paired else "not_paired")


def find_channel(mac):
    found = re.search(r"Channel: (\d+)", run("sdptool", "search", "--bdaddr", mac, "0xfd2d"))
    if not found:
        raise BudsError("no_response", "servicio de control no encontrado")
    return int(found.group(1))


def main(args):
    try:
        if args[:1] == ["set"] and len(args) == 3:
            command(args[1], args[2])  # valida antes de conectar
        elif args != ["status"]:
            raise BudsError("bad_request", "uso: status | set <ajuste> <valor>")
        buds = Buds(find_device())
        try:
            return buds.status() if args[0] == "status" else buds.set(args[1], args[2])
        finally:
            buds.close()
    except BudsError as e:
        return {"connected": False, "reason": e.reason, "detail": str(e)}
    except (OSError, subprocess.SubprocessError) as e:
        return {"connected": False, "reason": "no_response", "detail": str(e)}


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1:])))
