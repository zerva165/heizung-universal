from homeassistant.components.sensor import SensorEntity

from . import einrichten


class Messwert(SensorEntity):
    def __init__(self, a):
        self._attr_device_class = a.get("klasse")
        self._attr_native_unit_of_measurement = a.get("einheit")
        self._attr_native_value = a["wert"]


async def async_setup_entry(hass, entry, async_add_entities):
    einrichten(entry, "sensor", Messwert, async_add_entities)
