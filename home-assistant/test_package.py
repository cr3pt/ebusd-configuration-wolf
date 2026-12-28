"""Offline checks with representative ebusd JSON (PyYAML and Jinja2)."""
from pathlib import Path
import unittest

import jinja2
import yaml

package = yaml.safe_load(Path(__file__).with_name("fgb28.yaml").read_text())
entities = package["mqtt"]["sensor"] + package["mqtt"]["binary_sensor"]
templates = {e["default_entity_id"]: jinja2.Template(e["value_template"]) for e in entities}
operation = jinja2.Template(package["template"][0]["sensor"][0]["state"])


def mode(flame, demand):
    states = {"binary_sensor.fgb_plomien": flame, "sensor.fgb_zadanie": demand}
    return operation.render(states=states.get, is_state=lambda k, v: states[k] == v).strip()


class Package(unittest.TestCase):
    def test_states(self):
        for demand in ("CO", "CWU"):
            self.assertEqual(mode("off", demand), "Postój")
            self.assertEqual(mode("on", demand), demand)
        self.assertIn("bez rozpoznanego", mode("on", "unavailable"))

    def test_payloads(self):
        def read(name, field, value):
            return templates[name].render(value_json={field: {"value": value}}).strip()
        self.assertEqual(read("binary_sensor.fgb_plomien", "flame", 1), "ON")
        self.assertEqual(read("sensor.fgb_modulacja", "Capacity", 28), "28.0")
        self.assertEqual(read("sensor.fgb_modulacja", "Capacity", 32768), "None")
        self.assertEqual(read("sensor.fgb_zadanie", "status", "hotwater"), "CWU")
        self.assertEqual(read("sensor.fgb_mieszacz", "MixerStatus", "P+Mdwn"), "Pompa i zamykanie")
        self.assertIn("14", read("sensor.fgb_tryb_sterownika", "value", "Kaskada"))

    def test_read_only(self):
        self.assertEqual(len(templates), 7)
        self.assertEqual(set(package), {"mqtt", "template", "sensor"})
        for entity in entities:
            self.assertNotIn("command_topic", entity)
            self.assertGreater(entity["expire_after"], 0)


if __name__ == "__main__":
    unittest.main()
