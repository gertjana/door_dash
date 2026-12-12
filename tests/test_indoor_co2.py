"""CO₂ integration with Home Assistant and the dashboard image cache."""

import unittest
from unittest.mock import patch

from addon.app.config import Settings
from addon.app.main import _cache, _lookup_or_render
from addon.app.sources.local_sensors import LocalSensors, fetch_aqi, fetch_co2, fetch_voc_quality


class IndoorCo2Tests(unittest.TestCase):
    def setUp(self):
        _cache.clear()
        self.settings = Settings(indoor_co2_entity="sensor.test_co2")
        self.sensors = LocalSensors.from_query(indoor_temp=21, indoor_hum=48, battery_pct=87)

    def test_reads_configured_entity_and_rejects_invalid_values(self):
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            for raw, expected in [
                ("812.5", 812.5),
                ("0", 0),
                ("unavailable", None),
                ("unknown", None),
                ("nan", None),
                ("inf", None),
                ("-1", None),
                (None, None),
            ]:
                with self.subTest(raw=raw):
                    get_state.return_value = {"state": raw}
                    self.assertEqual(fetch_co2(self.settings), expected)
                    get_state.assert_called_with("sensor.test_co2")
            get_state.return_value = None
            self.assertIsNone(fetch_co2(self.settings))

    def test_disabled_entity_is_not_requested(self):
        self.settings.indoor_co2_entity = ""
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            self.assertIsNone(fetch_co2(self.settings))
            get_state.assert_not_called()

    def test_aqi_entity_and_unavailable_states(self):
        self.settings.indoor_aqi_entity = "sensor.test_aqi"
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            for raw, expected in [("42", 42), ("0", 0), ("unknown", None), ("nan", None), ("-1", None)]:
                with self.subTest(raw=raw):
                    get_state.return_value = {"state": raw}
                    self.assertEqual(fetch_aqi(self.settings), expected)
                    get_state.assert_called_with("sensor.test_aqi")
            self.settings.indoor_aqi_entity = ""
            get_state.reset_mock()
            self.assertIsNone(fetch_aqi(self.settings))
            get_state.assert_not_called()

    def test_aqi_is_rendered_and_refreshed(self):
        self.settings.indoor_aqi_entity = "sensor.test_aqi"
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            get_state.side_effect = lambda entity: {"state": "42"} if entity == "sensor.test_aqi" else None
            image, hit = _lookup_or_render(self.settings, self.sensors, None, "dashboard")
            self.assertFalse(hit)
            get_state.assert_any_call("sensor.test_aqi")
            get_state.side_effect = lambda _: None
            missing, hit = _lookup_or_render(
                self.settings, self.sensors, None, "dashboard", nocache=True
            )
            self.assertFalse(hit)
            self.assertNotEqual(image["png"], missing["png"])

    def test_voc_quality_state_and_unavailable_values(self):
        self.settings.indoor_voc_quality_entity = "sensor.test_voc"
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            for raw, expected in [
                ("  Excellent  ", "Excellent"),
                ("Very   good", "Very good"),
                ("unknown", None),
                (" Unavailable ", None),
                ("", None),
                (None, None),
            ]:
                with self.subTest(raw=raw):
                    get_state.return_value = {"state": raw}
                    self.assertEqual(fetch_voc_quality(self.settings), expected)
                    get_state.assert_called_with("sensor.test_voc")
            get_state.return_value = None
            self.assertIsNone(fetch_voc_quality(self.settings))
            self.settings.indoor_voc_quality_entity = ""
            get_state.reset_mock()
            self.assertIsNone(fetch_voc_quality(self.settings))
            get_state.assert_not_called()

    def test_voc_quality_appears_in_dashboard(self):
        self.settings.indoor_voc_quality_entity = "sensor.test_voc"
        with patch("addon.app.sources.local_sensors.HAClient.get_state") as get_state:
            get_state.side_effect = lambda entity: {"state": "Excellent"} if entity == "sensor.test_voc" else None
            image, hit = _lookup_or_render(self.settings, self.sensors, None, "dashboard")
            self.assertFalse(hit)
            get_state.assert_any_call("sensor.test_voc")
            get_state.side_effect = lambda _: None
            missing, _ = _lookup_or_render(self.settings, self.sensors, None, "dashboard", nocache=True)
            self.assertNotEqual(image["png"], missing["png"])

    def test_dashboard_renders_co2_and_cache_refreshes_it(self):
        def state(entity_id):
            return {"state": "812"} if entity_id == "sensor.test_co2" else None

        with patch("addon.app.ha_client.HAClient.get_state", side_effect=state) as get_state:
            first, hit = _lookup_or_render(self.settings, self.sensors, None, "dashboard")
            self.assertFalse(hit)
            get_state.assert_any_call("sensor.test_co2")
            get_state.reset_mock()
            cached, hit = _lookup_or_render(self.settings, self.sensors, None, "dashboard")
            self.assertTrue(hit)
            self.assertEqual(first["png"], cached["png"])
            get_state.assert_not_called()

            get_state.side_effect = lambda _: None
            missing, hit = _lookup_or_render(
                self.settings, self.sensors, None, "dashboard", nocache=True
            )
            self.assertFalse(hit)
            self.assertNotEqual(first["png"], missing["png"])
            get_state.assert_any_call("sensor.test_co2")

    def test_hidden_indoor_widget_does_not_fetch_co2(self):
        self.settings.show_local_sensors = False
        with patch("addon.app.sources.local_sensors.fetch_co2") as fetch:
            _lookup_or_render(self.settings, self.sensors, None, "dashboard", nocache=True)
            fetch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
