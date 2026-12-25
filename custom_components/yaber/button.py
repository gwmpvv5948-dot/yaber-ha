from .commands import INTENTS
from homeassistant.components.button import ButtonEntity
from . import YaberEntity


class Command(YaberEntity, ButtonEntity):
    async def async_press(self):
        await self.command(self.key)


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    buttons = [Command(c, "hdmi", "HDMI 1")]
    buttons.extend(Command(c, k, v[0]) for k, v in INTENTS.items())
    buttons.extend(Command(c, k, n) for k, n in (
        ("home", "Startseite"), ("back", "Zurück"), ("ok", "OK"),
        ("left", "Links"), ("right", "Rechts"), ("up", "Hoch"), ("down", "Runter"),
        ("menu", "Menü"), ("hdmi2", "HDMI 2"), ("av", "AV")))
    for key, name in (("start", "Start per Skript"), ("stop", "Ausschalten per Skript")):
        if entry.data.get(key):
            buttons.append(Command(c, key, name))
    if not entry.data.get("stop"):
        buttons.append(Command(c, "off", "Nur Projektor ausschalten (ADB)"))
    async_add_entities(buttons)
