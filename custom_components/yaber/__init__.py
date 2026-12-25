"""Yaber Local."""
import asyncio
import logging
from datetime import timedelta

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator
from .client import Projector

DOMAIN = "yaber"
PLATFORMS = ["binary_sensor", "sensor", "button", "media_player", "select", "remote"]
_LOG = logging.getLogger(__name__)


class YaberCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, _LOG, name=DOMAIN, config_entry=entry,
                         update_interval=timedelta(seconds=30))
        self.host = entry.data["host"]
        self.lock = asyncio.Lock()

    async def run(self, action):
        async with self.lock:
            try:
                return await self.hass.async_add_executor_job(
                    lambda: Projector(self.host).execute(action))
            except Exception as exc:
                if action == "status":
                    _LOG.debug("Yaber unavailable: %s", exc)
                    return None
                raise HomeAssistantError(f"Yaber {action}: {exc}") from exc

    async def _async_update_data(self):
        return await self.run("status")


class YaberEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, name):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = name
        self._attr_unique_id = f"{coordinator.host}_{key}"
        self._attr_device_info = dict(identifiers={(DOMAIN, coordinator.host)},
                                      manufacturer="Yaber", model="NL5H00X",
                                      name=f"Yaber {coordinator.host}")

    async def command(self, action):
        data = self.coordinator.config_entry.data
        if action in ("stop", "start") and data.get(action):
            await self.hass.services.async_call("script", "turn_on", {
                "entity_id": data[action]}, blocking=True)
            return
        if action == "start":
            raise HomeAssistantError("Kein Startskript eingerichtet")
        try:
            await self.coordinator.run("off" if action == "stop" else action)
        finally:
            await self.coordinator.async_request_refresh()

    @property
    def snapshot(self):
        return self.coordinator.data or {}

    @property
    def available(self):
        return self.key in ("connection", "start", "stop") or self.coordinator.data is not None


async def async_setup_entry(hass, entry):
    entry.runtime_data = coordinator = YaberCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
