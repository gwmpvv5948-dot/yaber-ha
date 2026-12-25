from homeassistant.components.select import SelectEntity
from . import YaberEntity
from .commands import SOURCES


class Input(YaberEntity, SelectEntity):
    _attr_options = list(SOURCES)

    @property
    def current_option(self):
        value = self.snapshot.get("source")
        return value if value in SOURCES else None

    async def async_select_option(self, option):
        await self.command(SOURCES[option])


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Input(entry.runtime_data, "input", "Eingang")])
