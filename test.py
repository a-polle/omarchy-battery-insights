import json
import runpy
import unittest
from unittest.mock import patch

module = runpy.run_path("battery-facts")
summarize = module["summarize"]
now = 1000000
series = [(now - 600 + i * 60, 12, 2) for i in range(11)]


def result(rates, levels=(), **props):
    return {key: value for key, value, _ in summarize(props, rates, levels, now)}


class BatteryTests(unittest.TestCase):
    def test_energy(self):
        facts = result(series[::-1], EnergyFull=40, Energy=30)
        self.assertEqual(facts["usedWeek"], 2)
        self.assertEqual(facts["reserve"], 22)
        self.assertEqual(facts["remaining"], 2.5)
        self.assertEqual(facts["equivalent"], .05)

    def test_gaps_and_transitions(self):
        self.assertEqual(result(series[:5] + series[8:])["usedWeek"], 1.2)
        self.assertEqual(result(series[:5] + [(now, 10, 1)]), {})
        self.assertEqual(result([(t - 604801, v, s) for t, v, s in series]), {})
        self.assertEqual(result([(now, 100, 1), (now + 1, 200, 2)]), {})

    def test_rolling_boundary(self):
        start = now - 86400
        rates = [(start - 60, 0, 2), (start + 60, 12, 2),
                 (start + 180, 12, 2), (start + 300, 12, 2)]
        self.assertEqual(result(rates)["usedDay"], (60 * 9 + 240 * 12) / 3600)

    def test_catalog(self):
        charging = [(t - 900, v, 1) for t, v, _ in series]
        facts = result(series + charging, [(now - 50, 13, 2), (now, 12, 2)],
                       Energy=30, EnergyFull=40, EnergyFullDesign=60, Voltage=12, ChargeCycles=100)
        self.assertEqual(facts["gainedWeek"], 2)
        self.assertEqual(facts["lowWeek"], 12)
        with open("i18n/en.json") as source:
            self.assertEqual(set(facts), set(json.load(source)) - {"browse"})
        self.assertEqual(len(facts), 31)

    def test_device_selection(self):
        path = "/org/freedesktop/UPower/devices/battery_"
        def device(supply):
            return {"PowerSupply": {"data": supply, "type": "b"},
                    "IsPresent": {"data": True, "type": "b"},
                    "Voltage": {"data": 12, "type": "d"}}
        devices = [path + "BAT0", path + "mouse"]
        main = module["main"]
        with patch.dict(main.__globals__, query=unittest.mock.Mock(
                side_effect=[devices, device(True), device(False), [], []])):
            self.assertEqual(main(), [["voltage", 12, 2]])
        with patch.dict(main.__globals__, query=unittest.mock.Mock(
                side_effect=[devices, device(True), device(True)])):
            self.assertEqual(main(), [])


if __name__ == "__main__":
    unittest.main()
