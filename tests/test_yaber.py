import unittest
from unittest.mock import patch
from custom_components.yaber import config_flow, binary_sensor, sensor, button
from custom_components.yaber.client import Projector, POWER, MENU, PLAYER

class Tests(unittest.TestCase):
    def setUp(self):
        self.p = Projector("127.0.0.1")
        self.focus = POWER
        self.xml = '<hierarchy><node text="Shutdown the projector?"/><node resource-id="com.zhiying.powerservice:id/ok" text="Ok" enabled="true" bounds="[10,20][30,40]"/></hierarchy>'
        self.events = ["1 onVideoAvailable"]
        def answer(cmd):
            if "model" in cmd: return "NL5H00X"
            if "Focus" in cmd: return self.focus
            if "dump /dev" in cmd: return self.xml
            if "logcat" in cmd: return self.events.pop(0) if len(self.events)>1 else self.events[0]
            if "tv_input" in cmd: return "HDMI0000C3"
            if "input tap" in cmd: self.focus = PLAYER
            return ""
        self.dev = self.enterContext(patch.object(self.p,"dev"))
        self.dev.shell.side_effect = answer
        self.enterContext(patch("custom_components.yaber.client.time.sleep"))

    def test_confirm(self):
        self.p.execute("off")
        self.dev.shell.assert_called_with("input tap 20 30")
        self.dev.close.assert_called_once()

    def test_wrong_dialog(self):
        self.xml = self.xml.replace("Shutdown","Restart")
        with self.assertRaises(ValueError): self.p.execute("off")
        self.assertNotIn("input tap", str(self.dev.shell.call_args_list))

    def test_model(self):
        self.dev.shell.side_effect = ["Other"]
        with self.assertRaises(ValueError): self.p.execute("off")
        self.assertEqual(self.dev.shell.call_count,1)

    def source(self):
        self.focus = MENU
        self.xml = self.xml.replace("powerservice:id/ok","sourceui:id/source_name").replace("Ok","HDMI1")
        self.p.execute("hdmi")

    def test_stale(self):
        with self.assertRaisesRegex(ValueError,"not confirmed"): self.source()

    def test_new(self):
        self.events.append("2 onVideoAvailable")
        self.source()
        self.assertEqual(self.p.status()["source"],"HDMI 1")

    def test_bad_key(self):
        self.focus = MENU
        with self.assertRaises(ValueError): self.p.execute("home; reboot")

    def test_volume_limits(self):
        self.focus = MENU
        for n in (-1, 101, True):
            with self.assertRaises(ValueError): self.p.execute(n)

    def test_shutdown_guard(self):
        with self.assertRaises(ValueError): self.p.execute("ok")


class Entities(unittest.IsolatedAsyncioTestCase):
    async def test_platforms(self):
        from homeassistant.core import HomeAssistant
        from unittest.mock import MagicMock
        from custom_components.yaber import YaberCoordinator, media_player, remote, select
        h = HomeAssistant("/tmp")
        e = MagicMock(data={"host":"127.0.0.1"})
        c = e.runtime_data = YaberCoordinator(h,e)
        c.async_set_updated_data({"volume":68,"source":"HDMI 1","muted":False})
        entities = []
        for mod in (media_player,remote,select,button,binary_sensor,sensor):
            await mod.async_setup_entry(h,e,entities.extend)
        self.assertEqual(len(entities),len({x.unique_id for x in entities}))
        self.assertEqual(entities[0].volume_level,0.68)
        self.assertEqual(entities[2].current_option,"HDMI 1")
        self.assertTrue(entities[0].supported_features)
        self.assertTrue(entities[1].is_on)
        c.async_set_updated_data(None)
        self.assertFalse(entities[0].available)
