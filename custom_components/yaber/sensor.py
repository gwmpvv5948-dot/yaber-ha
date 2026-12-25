from homeassistant.components.sensor import SensorEntity
from . import YaberEntity


class Source(YaberEntity, SensorEntity):
    @property
    def native_value(self):
        return (self.coordinator.data or {}).get(self.key)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Source(entry.runtime_data, "source", "Quelle"), Source(entry.runtime_data, "app", "Aktive App")])
