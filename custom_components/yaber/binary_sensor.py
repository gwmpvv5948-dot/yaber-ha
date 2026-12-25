from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from . import YaberEntity


class Flag(YaberEntity, BinarySensorEntity):
    @property
    def is_on(self):
        if self.key == "connection":
            return self.coordinator.data is not None
        return (self.coordinator.data or {}).get(self.key)


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    connection = Flag(c, "connection", "ADB")
    connection._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    async_add_entities([connection, Flag(c, "video", "HDMI 1 Videosignal"),
                        Flag(c, "dialog", "Abschaltdialog")])
