from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACAction, HVACMode
from homeassistant.const import UnitOfTemperature

from . import DOMAIN, einrichten


class Regler(ClimateEntity):
    def __init__(self, _a):
        self._attr_hvac_modes = [HVACMode.HEAT, HVACMode.OFF]
        self._attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON
        self._attr_temperature_unit = self._attr_native_temperature_unit = UnitOfTemperature.CELSIUS
        self._zigbee = DOMAIN == "hz_funk_b"  # wie Sonoff TRVZB: Grenze 4 °C, meldet auf „Aus“ seinen Frostschutz 7 °C als Sollwert
        if self._zigbee:
            self._attr_hvac_modes = [HVACMode.OFF, HVACMode.AUTO, HVACMode.HEAT]
        self._attr_min_temp, self._attr_max_temp, self._attr_target_temperature_step = (4, 35, 0.5) if self._zigbee else (5, 30.5, 0.5)
        self._attr_hvac_mode, self._attr_target_temperature, self._attr_current_temperature = HVACMode.HEAT, 5, 20.5

    @property
    def hvac_action(self):
        return HVACAction.IDLE

    async def async_set_temperature(self, **kw):
        if "temperature" in kw:
            self._attr_target_temperature = kw["temperature"]
        if kw.get("hvac_mode"):
            self._attr_hvac_mode = kw["hvac_mode"]
        self.async_write_ha_state()

    async def async_set_hvac_mode(self, hvac_mode):
        self._attr_hvac_mode = hvac_mode
        if hvac_mode == HVACMode.OFF and self._zigbee:
            self._attr_target_temperature = 7
        self.async_write_ha_state()


async def async_setup_entry(hass, entry, async_add_entities):
    einrichten(entry, "climate", Regler, async_add_entities)
