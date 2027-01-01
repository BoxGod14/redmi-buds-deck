#!/usr/bin/env python3
"""Talks to Redmi Buds over RFCOMM and prints JSON.

Usage:  buds.py status
        buds.py set <setting> <value>

Protocol and authentication ported from Gadgetbridge (AGPL-3.0),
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

CONTROL_UUID = "0000fd2d-"  # Xiaomi's control service
HEADER = b"\xfe\xdc\xba"
REQUEST = 0x40  # bit that tells requests from responses

OP_INFO, OP_ANC, OP_RUN_INFO, OP_REPORT = 0x02, 0x08, 0x09, 0x0E
OP_CHALLENGE, OP_CONFIRM = 0x50, 0x51
OP_SET, OP_GET, OP_NOTIFY = 0xF2, 0xF3, 0xF4

# Code of each value in the protocol.
MODES = {"off": 0, "anc": 1, "transparency": 2}
ANC_LEVELS = {"balanced": 0, "light": 1, "deep": 2, "adaptive": 3}
TRANSPARENCY = {"regular": 0, "voice": 1, "ambient": 2}
EQ = {"standard": 0x00, "voice": 0x01, "bass": 0x05, "treble": 0x06, "volume": 0x07, "custom": 0x0A, "balanced": 0x15}
TAP = {"play_pause": 1, "previous": 2, "next": 3, "volume_up": 4, "volume_down": 5, "none": 8}
LONG = {"assistant": 0, "sound_mode": 6, "none": 8}
ONOFF = {"on": 1, "off": 0}
GESTURES = {"double": (1, TAP), "triple": (2, TAP), "long": (3, LONG)}
SWITCHES = {"auto_answer": 0x03, "dual_connection": 0x04, "adaptive_anc": 0x25, "adaptive_sound": 0x29}


# --- models -----------------------------------------------------------------

def _gestures(tap, long):
    actions = {"double": tap, "triple": tap, "long": long}
    return {"%s_%s" % (g, side): actions[g] for g in GESTURES for side in ("left", "right")}


def _switches(*keys):
    return {key: ["on", "off"] for key in keys}


_ALL_MODES = ["anc", "off", "transparency"]
_TAPS = ["play_pause", "next", "previous", "volume_up", "volume_down"]
_BUDS_5_PRO = {
    "mode": _ALL_MODES,
    "anc_level": ["light", "balanced", "deep"],
    "transparency_type": ["regular", "voice", "ambient"],
    "eq": ["standard", "bass", "treble", "voice", "custom"],
    **_gestures(_TAPS, ["sound_mode", "assistant"]),
    **_switches("adaptive_anc", "adaptive_sound", "wear_detection", "dual_connection", "auto_answer"),
}

# What each model supports. Only the 3 Pro have been checked with real earbuds. I don't
# own the others: their data comes from the Gadgetbridge source code, which I trust. If
# something doesn't match yours, please open an issue on GitHub.
#
# The earbuds don't answer when asked about a setting they don't have, so only what is
# listed here is requested. For models that are not listed, only the battery is read.
MODELS = {
    "Redmi Buds 3 Pro": {
        "mode": _ALL_MODES,
        "anc_level": ["adaptive", "light", "balanced", "deep"],
        "transparency_type": ["regular", "voice"],
        "eq": ["standard", "bass", "treble", "voice"],
        **_gestures(_TAPS, ["sound_mode", "assistant"]),
        **_switches("wear_detection", "dual_connection", "auto_answer"),
    },
    "Redmi Buds 4 Active": {},
    "Redmi Buds 5 Pro": _BUDS_5_PRO,
    "Redmi Buds 6": _BUDS_5_PRO,
    "Redmi Buds 6 Pro": _BUDS_5_PRO,
    "Redmi Buds 6 Active": {
        "eq": ["standard", "bass", "treble", "voice", "volume"],
        **_gestures(_TAPS, ["assistant", "none"]),
    },
    "Redmi Buds 6 Lite": {
        "mode": _ALL_MODES,
        **_gestures(_TAPS + ["none"], ["sound_mode", "assistant"]),
        **_switches("auto_answer"),
    },
    "Redmi Buds 8 Active": {
        "eq": ["balanced", "bass", "treble", "voice", "volume", "custom"],
        **_gestures(_TAPS, ["assistant", "none"]),
        **_switches("adaptive_sound", "dual_connection"),
    },
    "Redmi Buds 8 Lite": {
        "eq": ["standard", "bass", "treble", "voice", "volume"],
        **_gestures(_TAPS, ["assistant", "none"]),
    },
}


def features_of(name):
    """Settings of a model. The whole name must match: a "6 Play" is not a "6"."""
    wanted = name.strip().casefold()
    for model, features in MODELS.items():
        if model.casefold() == wanted:
            return features
    # The 6 Lite sometimes have something before or after their name.
    return MODELS["Redmi Buds 6 Lite"] if "redmi buds 6 lite" in wanted else {}


class BudsError(Exception):
    def __init__(self, reason, detail=""):
        super().__init__(detail or reason)
        self.reason = reason


class NoAnswer(BudsError):
    """Still connected, but they did not answer a question."""

    def __init__(self):
        super().__init__("no_response")


# --- authentication (Bluetooth variant of SAFER+, 8 rounds) -----------------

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


# --- protocol ---------------------------------------------------------------

def encode(kind, op, seq, payload):
    body = (b"" if kind & REQUEST else b"\x00") + bytes([seq]) + payload
    return HEADER + bytes([kind, op]) + len(body).to_bytes(2, "big") + body + b"\xef"


def fields(payload):
    """Splits a length-index-value list into {index: value}."""
    out, i = {}, 0
    while i + 1 < len(payload) and payload[i]:
        out[payload[i + 1]] = payload[i + 2:i + 1 + payload[i]]
        i += payload[i] + 1
    return out


class Buds:
    def __init__(self, mac, model=""):
        self.seq, self.buf = 0, b""
        self.model, self.features = model, features_of(model)
        self.silent = set()  # unanswered questions are not repeated
        self.sock = self._connect(mac)
        try:
            self._request(OP_CHALLENGE, b"\x01" + os.urandom(16))
            self._wait(lambda kind, op, _: op == OP_CONFIRM and kind & REQUEST)
        except BaseException:
            self.sock.close()
            raise

    @staticmethod
    def _connect(mac):
        channel, deadline = find_channel(mac), time.monotonic() + 6
        while True:
            sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
            sock.settimeout(5)
            try:
                sock.connect((mac, channel))
                return sock
            except OSError as e:
                sock.close()
                # They only accept one control connection: wait for the other to finish.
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
                raise NoAnswer()
            self.sock.settimeout(left)
            try:
                data = self.sock.recv(1024)
            except socket.timeout:
                raise NoAnswer() from None
            if not data:
                raise BudsError("no_response", "connection closed")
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
                    raise BudsError("rejected", "code %d" % body[0])
                return payload

    def ask(self, op, payload, check=lambda p: True, seconds=4):
        self._request(op, payload)
        return self._wait(lambda kind, got, p: got == op and not kind & REQUEST and check(p), seconds)

    def config(self, code):
        """Value of a setting, or None if the earbuds don't have it."""
        if code in self.silent:
            return None
        try:
            return self.ask(OP_GET, bytes([0, code]), lambda p: len(p) > 3 and p[2] == code, 1.5)[3:]
        except NoAnswer:
            self.silent.add(code)
            return None

    def status(self):
        battery = fields(self.ask(OP_INFO, b"\xff" * 4)).get(7, b"\xff\xff\xff")
        values = self._settings()
        return {
            "connected": True,
            "model": self.model,
            "battery": {
                side: None if raw == 0xFF else {"level": raw & 0x7F, "charging": bool(raw & 0x80)}
                for side, raw in zip(("left", "right", "case"), battery)
            },
            "options": {key: self.features[key] for key in self.features if key in values},
            **values,
        }

    def _settings(self):
        """Settings of the model that the earbuds were able to report."""
        has, out = self.features, {}
        if "mode" in has or "wear_detection" in has:
            run = fields(self.ask(OP_RUN_INFO, b"\xff" * 4))
            if "mode" in has and run.get(0x09):
                out["mode"] = name_of(MODES, run[0x09][0])
            if "wear_detection" in has and run.get(0x0A):
                out["wear_detection"] = "on" if run[0x0A][0] == 0 else "off"
        if "anc_level" in has:
            effect = self.config(0x0B)
            if effect and len(effect) > 1:
                # They only report the level of the active mode.
                out["anc_level"] = name_of(ANC_LEVELS, effect[1]) if effect[0] == 1 else None
                out["transparency_type"] = name_of(TRANSPARENCY, effect[1]) if effect[0] == 2 else None
        if "eq" in has:
            eq = self.config(0x07)
            if eq:
                out["eq"] = name_of(EQ, eq[0])
        for key, code in SWITCHES.items():
            value = self.config(code) if key in has else None
            if value:
                out[key] = name_of(ONOFF, value[0])
        if "double_left" in has:
            raw = self.config(0x02) or b""
            taps = {raw[i]: raw[i + 1:i + 3] for i in range(0, len(raw) - 2, 3)}
            for gesture, (code, actions) in GESTURES.items():
                if code in taps:
                    out[gesture + "_left"] = name_of(actions, taps[code][0])
                    out[gesture + "_right"] = name_of(actions, taps[code][1])
        return out

    def set(self, key, value):
        if value not in self.features.get(key, ()):
            raise BudsError("bad_request", "%s does not support %s=%s" % (self.model, key, value))
        op, payload = command(key, value)
        self.ask(op, payload)
        # The change takes a moment to show up: read again until it does.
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
    """Translates a setting into its command. Rejects anything not in the tables."""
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
        if key in SWITCHES:
            return OP_SET, bytes([3, 0, SWITCHES[key], ONOFF[value]])
        gesture, _, side = key.partition("_")
        if gesture in GESTURES and side in ("left", "right"):
            code, actions = GESTURES[gesture]
            pair = (actions[value], 0xFF) if side == "left" else (0xFF, actions[value])
            return OP_SET, bytes([5, 0, 0x02, code, *pair])
    except KeyError:
        pass
    raise BudsError("bad_request", "%s=%s" % (key, value))


# --- system -----------------------------------------------------------------

def run(*args, timeout=8):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL).stdout


def find_device():
    """Address and name of the first connected earbuds that have the control service."""
    paired = False
    for mac in re.findall(r"^Device ([0-9A-F:]{17}) ", run("bluetoothctl", "devices"), re.M):
        info = run("bluetoothctl", "info", mac)
        name = re.search(r"^\s*Name: (.*?)\s*$", info, re.M)
        if name and "buds" in name.group(1).casefold() and CONTROL_UUID in info:
            paired = True
            if "Connected: yes" in info:
                return mac, name.group(1)
    raise BudsError("not_connected" if paired else "not_paired")


def find_channel(mac):
    """Asks the earbuds (SDP) which RFCOMM channel the control service is on."""
    wanted = bytes.fromhex("3503 19fd2d")     # service 0xfd2d
    attribute = bytes.fromhex("3503 090004")  # protocol list
    query = wanted + b"\xff\xff" + attribute + b"\x00"
    with socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET, socket.BTPROTO_L2CAP) as sock:
        sock.settimeout(5)
        sock.connect((mac, 1))
        sock.send(b"\x06\x00\x01" + len(query).to_bytes(2, "big") + query)
        answer = sock.recv(4096)
    found = re.search(rb"\x19\x00\x03\x08(.)", answer, re.S)  # RFCOMM and its channel
    if not found:
        raise BudsError("no_response", "control service not found")
    return found.group(1)[0]


def main(args):
    try:
        if args[:1] == ["set"] and len(args) == 3:
            command(args[1], args[2])  # validate before connecting
        elif args != ["status"]:
            raise BudsError("bad_request", "usage: status | set <setting> <value>")
        buds = Buds(*find_device())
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
