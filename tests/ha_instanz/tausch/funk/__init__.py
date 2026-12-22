"""Nur für die lokale Test-Instanz: Geräte mit mehreren Entitäten, wie Funk-Integrationen sie anlegen. Der Ordner wird zweimal eingespielt
(hz_funk_a = Bauart wie Homematic IP, hz_funk_b = Bauart wie Zigbee), damit ein Tausch zwischen zwei Integrationen prüfbar ist."""
from homeassistant.const import Platform

DOMAIN = __name__.rsplit(".", 1)[-1]
PLATTFORMEN = [Platform.CLIMATE, Platform.SENSOR, Platform.SWITCH, Platform.BINARY_SENSOR]
VENTIL = {"name": "Ventil-Öffnungsgrad", "einheit": "%", "wert": 0}
FEUCHTE_A = {"name": "Rel. Luftfeuchte", "klasse": "humidity", "einheit": "%", "wert": 50}
FEUCHTE_B = {"name": "Luftfeuchtigkeit", "klasse": "humidity", "einheit": "%", "wert": 51}
TEMP = {"name": "Temperatur", "klasse": "temperature", "einheit": "°C", "wert": 20.5}
LEISTUNG = {"name": "Leistung", "klasse": "power", "einheit": "W", "wert": 1}
GERAETE = {
    "hz_funk_a": {
        "HK Links": {"climate": True, "sensor": [TEMP, VENTIL, {"name": "Betriebsspannung", "klasse": "voltage", "einheit": "V", "wert": 3}]},
        "HK Rechts": {"climate": True, "sensor": [VENTIL]},
        "HK Ersatz": {"climate": True, "sensor": [TEMP, VENTIL]},
        "Wandfuehler": {"sensor": [TEMP, FEUCHTE_A, {"name": "Dampfkonzentration", "klasse": "absolute_humidity", "einheit": "g/m³", "wert": 8}]},
        "Steckdose Alt": {"switch": [{}], "sensor": [LEISTUNG]},
        "Kontakt Alt": {"binary_sensor": [{"name": "Kontakt", "klasse": "window"}]},
    },
    "hz_funk_b": {
        "Regler Zigbee": {"climate": True, "sensor": [TEMP, {"name": "Valve opening limit voltage", "einheit": "mV", "wert": 800},
                                                       {"name": "Valve closing limit voltage", "einheit": "mV", "wert": 700}]},
        "Regler Ventil Aus": {"climate": True, "sensor": [{"name": "Valve position", "einheit": "%", "wert": 0, "aus": True}]},
        "Fuehler Zigbee": {"sensor": [TEMP, FEUCHTE_B]},
        "Steckdose Neu": {"switch": [{}, {"name": "Kindersicherung", "kategorie": "config"}],
                          "sensor": [{"name": "Scheinleistung", "klasse": "apparent_power", "einheit": "VA", "wert": 1}, LEISTUNG,
                                     {"name": "Leistung Tagesmittel", "klasse": "power", "einheit": "W", "wert": 2}]},
        "Kontakt Neu": {"binary_sensor": [{"name": "Contact", "klasse": "door"}]},
    }}


def einrichten(entry, art, klasse, async_add_entities):
    out = []
    for geraet, teile in GERAETE[DOMAIN].items():
        angaben = teile.get(art)
        for a in ([{}] if angaben is True else angaben or []):
            e = klasse(a)
            e.has_entity_name = True
            e._attr_has_entity_name = True
            e._attr_name = a.get("name")
            e._attr_unique_id = f"{DOMAIN}_{geraet}_{a.get('name') or art}".lower().replace(" ", "_")
            e._attr_device_info = {"identifiers": {(DOMAIN, geraet)}, "name": geraet, "manufacturer": DOMAIN, "model": geraet.split()[0]}
            e._attr_entity_registry_enabled_default = not a.get("aus")
            e._attr_should_poll = False
            if a.get("kategorie"):
                from homeassistant.const import EntityCategory
                e._attr_entity_category = EntityCategory(a["kategorie"])
            out.append(e)
    async_add_entities(out)


async def async_setup_entry(hass, entry):
    await hass.config_entries.async_forward_entry_setups(entry, PLATTFORMEN)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATTFORMEN)
