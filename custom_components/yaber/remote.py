import asyncio
from homeassistant.components.remote import RemoteEntity
from homeassistant.exceptions import HomeAssistantError
from . import YaberEntity
from .commands import INTENTS, KEYS, SOURCES

ALLOWED = set(KEYS) | set(INTENTS) | set(SOURCES.values())


class Remote(YaberEntity, RemoteEntity):
    @property
    def is_on(self):
        return True if self.snapshot else None

    @property
    def extra_state_attributes(self):
        return {"commands": sorted(ALLOWED)}

    async def async_turn_on(self, **kwargs):
        await self.command("start")

    async def async_turn_off(self, **kwargs):
        await self.command("stop")

    async def async_send_command(self, command, **kwargs):
        commands = [command] if isinstance(command, str) else list(command)
        repeat = kwargs.get("num_repeats", 1)
        if not commands or not set(commands) <= ALLOWED or not 1 <= repeat * len(commands) <= 25:
            raise HomeAssistantError("Ungültige Yaber-Tastenfolge")
        for index, key in enumerate(commands * repeat):
            if index:
                await asyncio.sleep(kwargs.get("delay_secs", .4))
            await self.coordinator.run(key)
        await self.coordinator.async_request_refresh()


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Remote(entry.runtime_data, "remote", "Fernbedienung")])
