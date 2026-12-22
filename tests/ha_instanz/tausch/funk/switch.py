from homeassistant.components.switch import SwitchEntity

from . import einrichten


class Schalter(SwitchEntity):
    def __init__(self, _a):
        self._attr_is_on = True

    async def async_turn_on(self, **kw):
        self._attr_is_on = True
        self.async_write_ha_state()

    async def async_turn_off(self, **kw):
        self._attr_is_on = False
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    einrichten(entry, "switch", Schalter, async_add_entities)
