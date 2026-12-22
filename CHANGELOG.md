# Changelog

## 1.1.0 (2026-12-22)

### Deutsch

**Neu: nicht mehr an bestimmte Geräte gebunden**
- **Jedes Thermostat:** Statt Better Thermostat kann jedes Thermostat gewählt werden, das in Home Assistant heizen kann. Betriebsarten, Temperaturbereich
  und Schrittweite des Geräts werden beachtet. Kennt es kein „Aus“, gilt in Pausen (Fenster offen, PV-Heizen) die Frostschutz-Temperatur.
- **Klimagerät statt IR-Sender:** Klimaanlagen, die selbst in Home Assistant eingebunden sind (`climate`, z. B. über WLAN), werden direkt gesteuert –
  auch beim PV-Überschussheizen. Kein Anlernen nötig. IR-Sender und Steckdose gehen weiterhin.
- **PV-Heizen mit mehr Heizkörperthermostaten:** Auch Geräte, die ausgeschaltet keine Solltemperatur melden oder nicht bis 5 °C herunterregeln, gelten
  jetzt als geschlossen. Bisher startete PV-Heizen damit nie.

**Neu: Heizen nach Standort** (Konfigurieren → „Heizen nach Standort“)
- Sind alle gewählten Personen des Raums weg, gilt die Absenktemperatur. Arbeit und Schule zählen sofort, kurze Wege erst nach einer Wartezeit,
  auf dem Heimweg wird sofort wieder geheizt. Eine Klimaanlage an einer Schaltsteckdose kann dem Standort folgen.

**Verbessert**
- **Gerät austauschen:** Zugehörige Sensoren desselben Geräts (Ventil, Leistung, Luftfeuchte) werden mitgetauscht. Heizkörperthermostate anderer Bauart
  werden auch im Better Thermostat getauscht. Schlägt etwas fehl, wird der vorige Stand wiederhergestellt.
- **Deutlich weniger Automationsläufe und Datenbankeinträge** bei Klimaautomatik und PV-Heizen – die Regelung bleibt gleich.
- **Blueprints aktualisieren sich selbst:** Nach einem Update der Integration werden installierte Blueprints beim Start von Home Assistant erneuert
  (die alte Fassung wird gesichert).
- PV-Heizen bricht nicht mehr ab, wenn der Raumfühler nur selten meldet.

**Behoben**
- „Broken pipe“ beim Anlegen großer Räume
- „Translation error: UNCLOSED_TAG“ in zwei Dialogen

**Aktualisieren:** in HACS aktualisieren und Home Assistant neu starten. Bestehende Räume laufen unverändert weiter.

### English

- **No longer tied to specific devices:** any thermostat that can heat works instead of Better Thermostat (also without an *off* mode, with a higher minimum
  temperature or whole-degree steps). Air conditioners integrated as `climate` devices (e.g. Wi-Fi) are controlled directly, including PV surplus heating.
  PV heating accepts more radiator thermostats.
- **New: heating by location** (Configure → “Heating by location”): setback temperature while all people of the room are away.
- **Replace a device** now includes related sensors of the same device and radiator thermostats of a different type in Better Thermostat.
- **Far fewer automation runs and database entries**; installed blueprints are renewed automatically after an update (previous version is backed up).
- Fixed: “Broken pipe” when creating large rooms, “Translation error: UNCLOSED_TAG” in two dialogs, PV heating stopping early with rarely reporting room sensors.

**Updating:** update in HACS and restart Home Assistant. Existing rooms keep running unchanged.

## 1.0.0 (2026-11-20)

Erste öffentliche Fassung · First public release
