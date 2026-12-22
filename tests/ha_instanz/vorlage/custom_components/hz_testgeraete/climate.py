"""Nachgebildete climate-Geräte anderer Bauart: Thermostat ohne „Aus“, WLAN-Klimagerät und ein Klimagerät, das nur kühlen kann."""
from homeassistant.components.climate import ClimateEntity, ClimateEntityFeature, HVACMode
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature


async def async_setup_platform(hass, config, async_add_entities, discovery_info=None):
    async_add_entities([
        # nur ganze Grad, mindestens 7 °C, kein „Aus“ – und übernimmt aus climate.set_temperature nur die Temperatur
        Geraet("Fremd Thermostat", [HVACMode.AUTO, HVACMode.HEAT], HVACMode.AUTO, 7, 30, 1, modus_mit_temperatur=False),
        Geraet("WLAN Klima", [HVACMode.OFF, HVACMode.COOL, HVACMode.HEAT, HVACMode.FAN_ONLY], HVACMode.OFF, 18, 30, 1),
        Geraet("Nur Kuehlen", [HVACMode.OFF, HVACMode.COOL], HVACMode.OFF, 16, 30, 1)])


class Geraet(ClimateEntity):
    _attr_should_poll = False
    _attr_temperature_unit = UnitOfTemperature.CELSIUS

    def __init__(self, name, modi, modus, tmin, tmax, schritt, modus_mit_temperatur=True):
        self._attr_name = name
        self._attr_unique_id = "hz_test_" + name.lower().replace(" ", "_")
        self._attr_hvac_modes, self._attr_hvac_mode = modi, modus
        self._attr_min_temp, self._attr_max_temp, self._attr_target_temperature_step = tmin, tmax, schritt
        self._attr_target_temperature, self._attr_current_temperature = 20, 20
        self._attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE | (
            ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON if HVACMode.OFF in modi else ClimateEntityFeature(0))
        self._modus_mit_temperatur = modus_mit_temperatur
        self._befehle = []

    @property
    def extra_state_attributes(self):
        return {"befehle": list(self._befehle)}

    async def async_set_temperature(self, **kwargs):
        self._befehle.append(f"temperatur {kwargs.get(ATTR_TEMPERATURE)}")
        self._attr_target_temperature = kwargs.get(ATTR_TEMPERATURE)
        if kwargs.get("hvac_mode") and self._modus_mit_temperatur:
            self._attr_hvac_mode = kwargs["hvac_mode"]
        self.async_write_ha_state()

    async def async_set_hvac_mode(self, hvac_mode):
        self._befehle.append(f"modus {hvac_mode}")
        self._attr_hvac_mode = hvac_mode
        self.async_write_ha_state()

    async def async_turn_off(self):
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_turn_on(self):
        await self.async_set_hvac_mode(self._attr_hvac_modes[-1])
