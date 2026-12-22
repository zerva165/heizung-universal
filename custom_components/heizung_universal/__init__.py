"""Heizung Universal: Einrichtungsoberfläche für die drei Heizungs-Blueprints (ein Eintrag je Raum).

Die Regelung selbst läuft vollständig in den Blueprint-Automationen. Diese Integration legt beim Einrichten eines Raums
Blueprints, Helfer, Zeitpläne, Automationen und die Dashboard-Karte an und entfernt sie wieder, wenn der Raum gelöscht wird.
"""
import logging
import os

from .const import DOMAIN  # noqa: F401

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry):
    daten = hass.data.setdefault(DOMAIN, {})
    if not daten.get("bausteine_geprueft"):  # einmal je Start von Home Assistant
        daten["bausteine_geprueft"] = True
        hass.async_create_task(_bausteine_aktualisieren(hass))
    return True


async def _bausteine_aktualisieren(hass):
    """Installierte Blueprints dieser Integration auf den Stand des Pakets bringen (nach einem Update der Integration).
    Nur Blueprints, die schon installiert sind und eine andere Paketversion tragen; die alte Fassung wird unter
    config/heizung_universal/bausteine_sicherung/ gesichert. Danach werden die Automationen neu geladen (liest die Blueprints neu)."""
    from datetime import datetime
    from pathlib import Path

    from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
    from .assistent import raumassistent as ra

    def pruefen():
        ordner = Path(hass.config.path("blueprints", "automation"))
        sicherung = Path(hass.config.path("heizung_universal", "bausteine_sicherung"))
        stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
        geaendert = []
        for pfad in ra.BP.values():
            ziel, quelle = ordner / pfad, ra.BP_ORDNER / Path(pfad).name
            if not ziel.exists() or not quelle.exists():
                continue
            alt, neu = ziel.read_text(encoding="utf-8"), quelle.read_text(encoding="utf-8")
            if alt == neu or ra.bp_version(alt) == ra.bp_version(neu):
                continue
            sicherung.mkdir(parents=True, exist_ok=True)
            (sicherung / f"{ziel.stem}_{stempel}.yaml").write_text(alt, encoding="utf-8")
            neben = ziel.with_suffix(".neu")  # erst vollständig schreiben, dann austauschen: niemand liest eine halbe Datei
            neben.write_text(neu, encoding="utf-8")
            os.replace(neben, ziel)
            geaendert.append(ziel.name)
        return geaendert

    try:
        geaendert = await hass.async_add_executor_job(pruefen)
    except Exception:  # noqa: BLE001 – dann bleiben die bisherigen Blueprints aktiv
        _LOGGER.exception("Blueprints von Heizung Universal nicht aktualisiert")
        return
    if not geaendert:
        return
    _LOGGER.info("Heizung Universal: Blueprints auf den Stand des Pakets gebracht: %s", ", ".join(geaendert))

    async def neu_laden(_=None):
        await hass.services.async_call("automation", "reload", blocking=True)

    if hass.is_running:
        await neu_laden()
    else:
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, neu_laden)


async def async_unload_entry(hass, entry):
    return True


async def async_remove_entry(hass, entry):
    """Raum gelöscht: Automationen, Helfer und Karte dieses Raums entfernen; eine abgeschaltete alte Steuerung wird wieder
    eingeschaltet (sofern sie nicht schon endgültig gelöscht wurde). Die Blueprints bleiben installiert."""
    from .assistent import raumassistent as ra
    from .verbindung import mit_verbindung

    r = entry.data.get("rueckbau")
    if not r:
        return
    alt = r.get("alt")
    alt_zurueck = bool(alt) and entry.data.get("alt_status", "neu_aktiv") == "neu_aktiv"

    def entfernen(ha):
        fehler = []
        if alt_zurueck:  # Raum wird entfernt → die alte Steuerung übernimmt wieder
            from .assistent import altsteuerung as al
            fehler += al.wiederherstellen(ha, alt)
            fehler += ra.alte_karten_zurueck(ha, r.get("alte_karten") or [])
        return fehler + ra.rueckbau_ausfuehren(ha, r)

    try:
        fehler = await mit_verbindung(hass, entfernen)
    except Exception:  # noqa: BLE001
        _LOGGER.exception("Rückbau des Raums %s fehlgeschlagen", entry.title)
        return
    bf = entry.data.get("bt_fenster") or {}
    if bf.get("bt"):
        from .config_flow import bt_fenster_setzen
        zurueck = bf.get("alt") if bf.get("alt") and hass.states.get(bf["alt"]) is not None else None
        try:
            await bt_fenster_setzen(hass, bf["bt"], zurueck)
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Fenstersensor von Better Thermostat nach dem Entfernen von %s nicht zurückgestellt", entry.title)
    for f in fehler:
        _LOGGER.warning("Rückbau %s: %s", entry.title, f)
