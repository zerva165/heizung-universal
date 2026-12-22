"""Gerät austauschen – alles, was zum selben Gerät gehört, wird mitgetauscht.

Ein Gerät besteht in Home Assistant aus mehreren Entitäten: Das Heizkörperthermostat hat einen Ventilsensor (PV-Heizen), die Steckdose der
Klimaanlage einen Leistungssensor (Klimaautomatik, PV-Heizen), der Raumfühler einen Feuchtesensor (Better Thermostat). Dieses Modul findet zu
jeder verwendeten Entität des alten Geräts die passende am neuen Gerät (nur lesend) und tauscht Heizkörperthermostate anderer Bauart über
den eigenen Einstellungsdialog von Better Thermostat – so bestimmt Better Thermostat Anbindung und Kalibrierung selbst.
"""
from __future__ import annotations

from types import SimpleNamespace
import re

try:  # Home Assistant 2026.11 verwendet probatio, ältere Versionen voluptuous (gleiche Schreibweise)
    import probatio as vol
except ImportError:  # pragma: no cover
    import voluptuous as vol

from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

KONTAKT = {"window", "door", "opening", "garage_door"}
EINSCHALTBAR = {"integration", "user", "hass"}  # nicht: ganzes Gerät oder ganze Integration deaktiviert
VENTIL_WORTE = ("ventil", "valve", "offnungsgrad", "öffnungsgrad", "heating_demand", "heating demand")
# Einstellungen je Heizkörperthermostat, die von der Bauart unabhängig sind und beim Tausch auf eine andere Bauart mitgenommen werden.
# Kalibrierungsart, Ventilsteuerung und Homematic-Schalter gehören zur Bauart: Dort gilt der Vorschlag von Better Thermostat.
BT_MITNEHMEN = ("calibration_mode", "protect_overheating", "no_off_system_mode", "valve_maintenance", "child_lock")


def info(hass, eintrag):
    """Kenndaten einer Entität aus Register und aktuellem Zustand."""
    st = hass.states.get(eintrag.entity_id)
    a = st.attributes if st else {}
    return SimpleNamespace(
        eid=eintrag.entity_id, domain=eintrag.entity_id.split(".", 1)[0], plattform=eintrag.platform, aus=bool(eintrag.disabled_by),
        einschaltbar=str(eintrag.disabled_by or "") in EINSCHALTBAR,
        klasse=str(eintrag.device_class or eintrag.original_device_class or a.get("device_class") or ""),
        einheit=str(eintrag.unit_of_measurement or a.get("unit_of_measurement") or ""),
        name=str(eintrag.original_name or "").strip().lower(), schluessel=str(eintrag.translation_key or ""),
        kategorie=str(eintrag.entity_category or ""), anzeige=eintrag.name or eintrag.original_name or (st.name if st else eintrag.entity_id))


def ist_ventil(i):
    """Ventilöffnung in Prozent. Messwerte wie „Valve opening limit voltage“ (mV) sind keine Ventilöffnung."""
    text = f"{i.eid} {i.name} {i.schluessel}".lower()
    return (i.domain == "sensor" and i.einheit in ("%", "") and not i.klasse
            and (i.schluessel in ("pipe_level", "valve_position") or any(w in text for w in VENTIL_WORTE)))


def art(i):
    """Wofür eine Entität da ist – nur gleiche Arten werden gegeneinander getauscht."""
    if ist_ventil(i):
        return ("ventil",)
    if i.domain == "sensor":
        return ("sensor", i.klasse, i.einheit if i.klasse in ("power", "") else "")
    if i.domain == "binary_sensor":
        return ("binary_sensor", "kontakt" if i.klasse in KONTAKT else i.klasse)
    return (i.domain, i.kategorie)


def _geraet(reg, eid):
    e = reg.async_get(eid) if eid else None
    return e.device_id if e else None


def geschwister(hass, alt, verwendet):
    """Weitere verwendete Entitäten desselben Geräts wie alt. → [entity_id]"""
    reg = er.async_get(hass)
    geraet = _geraet(reg, alt)
    return sorted(x for x in set(verwendet) if x != alt and _geraet(reg, x) == geraet) if geraet else []


def _punkte(alt, k):
    return ((4 if alt.schluessel and alt.schluessel == k.schluessel else 0) + (4 if alt.name and alt.name == k.name else 0)
            + (2 if alt.einheit == k.einheit else 0) + (1 if "device" not in k.eid else 0))


def zuordnen(hass, alt, neu, mit):
    """Zu jeder Entität aus mit (gleiches Gerät wie alt) die passende am Gerät von neu.
    Ist der passende Sensor in Home Assistant deaktiviert, wird er trotzdem verwendet und danach eingeschaltet (aktivieren=True).
    → [SimpleNamespace(alt, anzeige, neu oder None, auswahl, grund, aktivieren)]. Gehört neu zum selben Gerät, wird nur die eine Entität getauscht → []."""
    reg = er.async_get(hass)
    g_neu = _geraet(reg, neu)
    if not mit or (g_neu and g_neu == _geraet(reg, alt)):
        return []
    alle = [info(hass, e) for e in er.async_entries_for_device(reg, g_neu, include_disabled_entities=True)] if g_neu else []
    haupt = reg.async_get(neu)
    vergeben, out = {neu}, []
    for eid in mit:
        a = info(hass, reg.async_get(eid))
        erg = SimpleNamespace(alt=eid, anzeige=a.anzeige, neu=None, auswahl=[], grund="", aktivieren=False)
        out.append(erg)
        if not g_neu:
            erg.grund = "das neue Gerät ist keinem Gerät in Home Assistant zugeordnet"
            continue
        passend = [k for k in alle if art(k) == art(a) and k.eid not in vergeben]
        gleiche = [k for k in passend if haupt and k.plattform == haupt.platform]  # Zusatzsensoren anderer Integrationen (z. B. PowerCalc) nur ersatzweise
        passend = gleiche or passend
        aktiv = [k for k in passend if not k.aus] or [k for k in passend if k.einschaltbar]
        if not a.klasse and art(a)[0] == "sensor":  # ohne Geräteklasse nur bei gleichem Namen eindeutig
            aktiv = [k for k in aktiv if (a.name and a.name == k.name) or (a.schluessel and a.schluessel == k.schluessel)]
        aktiv.sort(key=lambda k: (-_punkte(a, k), k.eid))
        erg.auswahl = [k.eid for k in aktiv]
        if aktiv and (len(aktiv) == 1 or _punkte(a, aktiv[0]) > _punkte(a, aktiv[1])):
            erg.neu, erg.aktivieren = aktiv[0].eid, aktiv[0].aus
            vergeben.add(erg.neu)
        elif aktiv:
            erg.grund = "mehrere passen: " + ", ".join(erg.auswahl)
        elif passend:
            erg.grund = "am neuen Gerät vorhanden, aber das ganze Gerät ist in Home Assistant deaktiviert: " + ", ".join(k.eid for k in passend)
        else:
            erg.grund = "das neue Gerät hat keinen solchen Sensor"
    return out


def neuer_ventilsensor(hass, alt, neu):
    """Ventilsensor des neuen Heizkörperthermostats, wenn das alte keinen hatte (z. B. Sonoff TRVZB → Homematic IP). → (entity_id, aktivieren) oder None"""
    reg = er.async_get(hass)

    def ventile(eid):
        g = _geraet(reg, eid)
        return [i for i in (info(hass, e) for e in er.async_entries_for_device(reg, g, include_disabled_entities=True)) if ist_ventil(i)] if g else []
    if not alt.startswith("climate.") or ventile(alt):
        return None
    da = [i for i in ventile(neu) if not i.aus] or [i for i in ventile(neu) if i.einschaltbar]
    return (da[0].eid, da[0].aus) if len(da) == 1 else None


def aktivieren(hass, eids):
    """Deaktivierte Sensoren einschalten – wie „Aktivieren“ in der Oberfläche; Home Assistant lädt die Geräte-Integration danach selbst neu (ca. 30 s)."""
    reg = er.async_get(hass)
    for eid in eids:
        e = reg.async_get(eid)
        if e is not None and str(e.disabled_by or "") in EINSCHALTBAR:
            reg.async_update_entity(eid, disabled_by=None)


# ---------------------------------------------------------------------- Better Thermostat: Heizkörperthermostat anderer Bauart
def _vorgaben(schema):
    """Eingaben eines Formulars so, wie die Oberfläche sie unverändert absenden würde (Vorgaben und Vorschläge)."""
    werte = {}
    for feld in schema.schema:
        vorgabe = getattr(feld, "default", vol.UNDEFINED)
        if vorgabe is not vol.UNDEFINED and vorgabe is not None:
            werte[str(feld)] = vorgabe() if callable(vorgabe) else vorgabe
        else:
            vorschlag = (getattr(feld, "description", None) or {}).get("suggested_value")
            if vorschlag is not None:
                werte[str(feld)] = vorschlag
    return werte


async def bt_dialog(hass, eintrag, paare):
    """Tauscht Geräte über den Einstellungsdialog von Better Thermostat: erste Seite mit den ersetzten Geräten, danach je Heizkörper die
    gespeicherten Einstellungen. Ein neuer Heizkörper bekommt die Vorschläge von Better Thermostat für seine Bauart plus die bauart-
    unabhängigen Einstellungen des alten (z. B. „Mindesttemperatur statt Aus“). Fehler → Ausnahme, gespeichert wird dann nichts."""
    def ersetzt(w):
        if isinstance(w, list):
            return [y for y in (paare.get(x, x) if isinstance(x, str) else x for x in w) if y]
        return paare.get(w, w) if isinstance(w, str) else w

    alt_adv = {t["trv"]: dict(t.get("advanced") or {}) for t in {**eintrag.data, **eintrag.options}.get("thermostat") or [] if isinstance(t, dict)}
    neu_zu_alt = {n: a for a, n in paare.items() if n and a in alt_adv}
    ablauf = hass.config_entries.options
    erg = await ablauf.async_init(eintrag.entry_id)
    offen = erg.get("flow_id")
    try:
        ohne_mitnahme = False
        for _ in range(2 * len(alt_adv) + 4):
            if erg["type"] != FlowResultType.FORM:
                break
            schritt, werte = erg["step_id"], _vorgaben(erg["data_schema"])
            mitgenommen = {}
            if schritt == "user":
                werte = {k: v for k, v in ((k, ersetzt(v)) for k, v in werte.items()) if v is not None}
            elif schritt == "advanced":
                trv = (erg.get("description_placeholders") or {}).get("trv")
                if trv in neu_zu_alt and not ohne_mitnahme:
                    mitgenommen = {k: v for k, v in alt_adv[neu_zu_alt[trv]].items() if k in BT_MITNEHMEN and k in werte and v is not None}
            else:
                raise ValueError(f"unbekannter Schritt „{schritt}“")
            try:
                naechster = await ablauf.async_configure(erg["flow_id"], {**werte, **mitgenommen})
                fehler = naechster.get("errors") if naechster["type"] == FlowResultType.FORM else None
            except vol.Invalid as ex:
                naechster, fehler = erg, str(ex)
            if fehler:
                if not mitgenommen:
                    raise ValueError(str(fehler))
                ohne_mitnahme = True  # diese Bauart kennt eine der Einstellungen nicht: nur die Vorschläge von Better Thermostat verwenden
            else:
                ohne_mitnahme = False
            erg = naechster
        if erg["type"] != FlowResultType.CREATE_ENTRY:
            raise ValueError(f"Dialog endete mit {erg.get('reason') or erg['type']}")
        offen = None
    finally:
        if offen:
            try:
                ablauf.async_abort(offen)
            except Exception:  # noqa: BLE001 – Dialog ist schon beendet
                pass


# ---------------------------------------------------------------------- Verwendung außerhalb dieser Integration (nur Hinweis)
def automationen_mit(hass, eids, eigene_ids):
    """Automationen und Skripte außerhalb dieser Integration, die eine dieser Entitäten verwenden. → [„Automation „Name““]"""
    from homeassistant.components.automation import automations_with_entity  # noqa: PLC0415 – erst zur Laufzeit geladen
    from homeassistant.components.script import scripts_with_entity  # noqa: PLC0415
    reg = er.async_get(hass)
    out = []
    for text, suche in (("Automation", automations_with_entity), ("Skript", scripts_with_entity)):
        for x in sorted({y for e in eids for y in suche(hass, e)}):
            r = reg.async_get(x)
            if r is not None and r.unique_id in eigene_ids:
                continue
            st = hass.states.get(x)
            out.append(f"{text} „{st.name if st else x}“")
    return out


def dashboards_mit(ha, eids):
    """Dashboards (in der Oberfläche bearbeitbare), in deren Karten eine dieser Entitäten steht. → [„Dashboard „Titel““]"""
    muster = re.compile(r"(?<![\w.])(?:" + "|".join(re.escape(e) for e in eids) + r")(?!\w)")
    out = []
    for url, titel in [(None, "Übersicht")] + [(b["url_path"], b.get("title") or b["url_path"]) for b in ha.befehl("lovelace/dashboards/list")
                                              if b.get("mode") == "storage"]:
        try:
            cfg = ha.befehl("lovelace/config", url_path=url)
        except Exception:  # noqa: BLE001 – automatisch erzeugtes oder leeres Dashboard
            continue
        if muster.search(str(cfg)):
            out.append(f"Dashboard „{titel}“")
    return out
