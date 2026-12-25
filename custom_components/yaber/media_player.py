from homeassistant.components.media_player import (
    MediaPlayerEntity, MediaPlayerEntityFeature as Feature, MediaPlayerState)
from . import YaberEntity
from .commands import SOURCES


class Player(YaberEntity, MediaPlayerEntity):
    _attr_source_list = list(SOURCES)

    @property
    def supported_features(self):
        features = (Feature.SELECT_SOURCE | Feature.VOLUME_SET | Feature.VOLUME_STEP |
                    Feature.VOLUME_MUTE | Feature.TURN_OFF)
        if self.coordinator.config_entry.data.get("start"):
            features |= Feature.TURN_ON
        return features

    @property
    def available(self):
        return super().available or bool(self.coordinator.config_entry.data.get("start"))

    @property
    def state(self):
        return MediaPlayerState.ON if self.snapshot else None

    @property
    def source(self):
        return self.snapshot.get("source")

    @property
    def volume_level(self):
        volume = self.snapshot.get("volume")
        return volume / 100 if volume is not None else None

    @property
    def is_volume_muted(self):
        return self.snapshot.get("muted")

    async def async_select_source(self, source):
        await self.command(SOURCES[source])

    async def async_set_volume_level(self, volume):
        await self.command(round(100 * volume))

    async def async_volume_up(self):
        await self.command("volume_up")

    async def async_volume_down(self):
        await self.command("volume_down")

    async def async_mute_volume(self, mute):
        await self.command("mute_on" if mute else "mute_off")

    async def async_turn_on(self):
        await self.command("start")

    async def async_turn_off(self):
        await self.command("stop")


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Player(entry.runtime_data, "player", None)])
