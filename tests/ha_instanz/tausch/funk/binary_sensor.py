from homeassistant.components.binary_sensor import BinarySensorEntity

from . import einrichten


class Kontakt(BinarySensorEntity):
    def __init__(self, a):
        self._attr_device_class = a.get("klasse")
        self._attr_is_on = False


async def async_setup_entry(hass, entry, async_add_entities):
    einrichten(entry, "binary_sensor", Kontakt, async_add_entities)
