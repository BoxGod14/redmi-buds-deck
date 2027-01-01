"""Pruebas con unos auriculares simulados. Ejecutar con:  python3 -m unittest -v test_buds

Comprueban que el codigo hace lo que dice la tabla de modelos, no que la tabla sea
correcta: eso solo se puede saber con unos auriculares de verdad.
"""
import socket
import threading
import unittest
from unittest import mock

import buds


class FakeBuds(threading.Thread):
    """Habla el protocolo como unos auriculares: a lo que no conoce, no contesta."""

    def __init__(self, features):
        super().__init__(daemon=True)
        self.client, self.sock = socket.socketpair()
        self.authenticated, self.asked, self.run_info, self.configs = False, [], {}, {}
        if "mode" in features:
            self.run_info[0x09] = b"\x01"
        if "wear_detection" in features:
            self.run_info[0x0A] = b"\x01"
        if "anc_level" in features:
            self.configs[0x0B] = bytearray([1, 0])
        if "eq" in features:
            self.configs[0x07] = bytearray([buds.EQ[features["eq"][0]]])
        for key, code in buds.SWITCHES.items():
            if key in features:
                self.configs[code] = bytearray([0])
        if "double_left" in features:
            self.configs[0x02] = bytearray([1, 1, 1, 2, 3, 3, 3, 0, 0])
        self.start()

    def reply(self, op, seq, payload=b""):
        self.sock.sendall(buds.encode(0x04, op, seq, payload))

    def run(self):
        buf, challenge = b"", bytes(range(16))
        while True:
            try:
                data = self.sock.recv(1024)
            except OSError:
                return
            if not data:
                return
            buf += data
            while len(buf) >= 7 and len(buf) >= 8 + int.from_bytes(buf[5:7], "big"):
                size = int.from_bytes(buf[5:7], "big")
                kind, op, body, buf = buf[3], buf[4], buf[7:7 + size], buf[8 + size:]
                if not kind & buds.REQUEST:
                    if op == buds.OP_CHALLENGE:
                        self.authenticated = body[3:] == buds.challenge_response(challenge)
                        self.sock.sendall(buds.encode(0xC0, buds.OP_CONFIRM, 2, b"\x01\x00"))
                    continue
                self.answer(op, body[0], body[1:], challenge)

    def answer(self, op, seq, payload, challenge):
        if op == buds.OP_CHALLENGE:
            self.reply(op, seq, b"\x01" + bytes(16))
        elif op == buds.OP_CONFIRM:
            self.reply(op, seq, b"\x01")
            self.sock.sendall(buds.encode(0xC0, buds.OP_CHALLENGE, 1, b"\x01" + challenge))
        elif op == buds.OP_INFO:
            self.reply(op, seq, b"\x04\x07\x1d\xae\xff")
        elif op == buds.OP_RUN_INFO:
            self.reply(op, seq, b"".join(bytes([1 + len(v), k]) + v for k, v in self.run_info.items()))
        elif op == buds.OP_GET:
            self.asked.append(payload[1])
            value = self.configs.get(payload[1])
            if value is not None:
                self.reply(op, seq, bytes([len(value) + 2, 0, payload[1]]) + value)
        elif op == buds.OP_ANC:
            self.run_info[{4: 0x09, 6: 0x0A}[payload[1]]] = payload[2:3]
            if payload[1] == 4 and 0x0B in self.configs:
                self.configs[0x0B][0] = payload[2]
            self.reply(op, seq)
        elif op == buds.OP_SET:
            code, value = payload[2], payload[3:]
            if code == 0x02:
                row = self.configs[code].index(value[0]) if value[0] != 3 else 6
                for i in (1, 2):
                    if value[i] != 0xFF:
                        self.configs[code][row + i] = value[i]
            else:
                self.configs[code][:] = value
            self.reply(op, seq)


class ModelTest(unittest.TestCase):
    def connect(self, model, features=None):
        fake = FakeBuds(buds.features_of(model) if features is None else features)
        self.addCleanup(fake.sock.close)
        self.addCleanup(fake.client.close)
        with mock.patch.object(buds.Buds, "_connect", staticmethod(lambda mac: fake.client)):
            return buds.Buds("", model), fake

    def test_every_option_of_every_model(self):
        for model, features in buds.MODELS.items():
            with self.subTest(model), mock.patch.object(buds.time, "sleep"):
                device, fake = self.connect(model)
                status = device.status()
                self.assertTrue(fake.authenticated)
                self.assertEqual(status["options"], features)
                self.assertEqual(status["battery"], {
                    "left": {"level": 29, "charging": False}, "right": {"level": 46, "charging": True}, "case": None})
                for key, values in features.items():
                    if key == "anc_level":
                        device.set("mode", "anc")
                    if key == "transparency_type":
                        device.set("mode", "transparency")
                    for value in values:
                        result = device.set(key, value)
                        self.assertEqual((result[key], result.get("error")), (value, None), key)
                self.assertLessEqual(set(fake.asked), set(fake.configs), "pregunta por algo que no tiene")
                device.close()

    def test_names(self):
        self.assertIs(buds.features_of("REDMI Buds 8 Lite"), buds.MODELS["Redmi Buds 8 Lite"])
        self.assertIs(buds.features_of("Xiaomi Redmi Buds 6 Lite (BT)"), buds.MODELS["Redmi Buds 6 Lite"])
        self.assertEqual(buds.features_of("Redmi Buds 6 Play"), {})

    def test_unknown_model_only_shows_battery(self):
        device, fake = self.connect("Redmi Buds 99")
        status = device.status()
        self.assertEqual((status["options"], status["battery"]["left"]["level"], fake.asked), ({}, 29, []))

    def test_missing_setting_is_hidden_and_not_asked_again(self):
        features = dict(buds.MODELS["Redmi Buds 3 Pro"])
        del features["eq"]
        device, fake = self.connect("Redmi Buds 3 Pro", features)
        self.assertNotIn("eq", device.status()["options"])
        self.assertIn("mode", device.status()["options"])
        self.assertEqual(fake.asked.count(0x07), 1)

    def test_rejects_what_the_model_lacks(self):
        device, _ = self.connect("Redmi Buds 6 Active")
        for key, value in (("mode", "anc"), ("double_left", "none"), ("eq", "inventado")):
            with self.assertRaises(buds.BudsError) as error:
                device.set(key, value)
            self.assertEqual(error.exception.reason, "bad_request")

    def test_lost_connection_is_an_error(self):
        device, fake = self.connect("Redmi Buds 3 Pro")
        fake.sock.shutdown(socket.SHUT_RDWR)
        with self.assertRaises((buds.BudsError, OSError)):
            device.status()


if __name__ == "__main__":
    unittest.main()
