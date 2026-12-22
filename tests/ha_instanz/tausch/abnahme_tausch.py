#!/usr/bin/env python3
"""Abnahme „Gerät austauschen“ (ab 1.13.0) in einer ECHTEN lokalen Home-Assistant-Instanz mit dem ECHTEN Better Thermostat 2.0.1 (Port 8125).

Geräte haben hier mehrere Entitäten (Heizkörperthermostat + Ventil, Fühler + Feuchte, Steckdose + Leistung) aus zwei Integrationen.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abnahme as ab  # noqa: E402

ab.URL = "http://127.0.0.1:8125"
from abnahme import ERG, HA, funktionen, geraete, profil, pruefe, titel  # noqa: E402

ARBEIT = Path(sys.argv[1])
ALLE = ab.ALLE


def main():
    ha = HA(ab.URL, ab.anmelden(), timeout=60)
    ha.verbinden()

    def speicher(domain, titel_=None):
        """Gespeicherter Eintrag mit Daten und Optionen (die REST-Liste enthält beides nicht); HA schreibt ihn mit kurzer Verzögerung."""
        d = json.loads((ARBEIT / ".storage" / "core.config_entries").read_text(encoding="utf-8"))["data"]["entries"]
        return next(e for e in d if e["domain"] == domain and (titel_ is None or e["title"] == titel_))

    def bt():
        return speicher("better_thermostat")["options"]

    def trvs():
        return [t["trv"] for t in bt()["thermostat"]]

    def inp(rolle, raum="wohnzimmer"):
        return ha.auto_cfg(f"hz_{raum}_{rolle}")["use_blueprint"]["input"]

    def a_raum(raum="Wohnzimmer"):
        return speicher("heizung_universal", raum)["data"]["a"]

    def tausch(alt, neu, raum="Wohnzimmer", zugehoerig=None, **mehr):
        """Dialog ausführen. Rückgabe: (Ergebnis, erste Seite, zweite Seite, Seite „Zugehörige Sensoren“ oder None)"""
        s1, s2, s3 = [], [], []
        r = ha.ablauf({"init": {"next_step_id": "geraet"}, "geraet": lambda sch: s1.append(sch) or {"alt": alt},
                       "geraet_neu": lambda sch: s2.append(sch) or ({"neu": neu, **mehr} if len(s2) == 1 or not sch.get("errors") else None),
                       "geraet_zugehoerig": lambda sch: s3.append(sch) or (zugehoerig or {})}, optionen_fuer=ha.eintrag(raum)["entry_id"])
        return r, s1[0], s2[-1], (s3[0] if s3 else None)

    def text(r):
        return " ".join((r.get("description_placeholders") or {}).values())

    # ------------------------------------------------------------------ Vorbereitung
    titel("Vorbereitung: Testgeräte, echtes Better Thermostat mit zwei Heizkörpern, Räume mit Klima, Steckdose und PV-Heizen")
    for d in ("hz_funk_a", "hz_funk_b"):
        ha.rest("POST", "/api/config/config_entries/flow", {"handler": d})
    ha.warte(lambda: ha.s("climate.hk_links") and ha.s("climate.regler_zigbee"))
    pruefe(all(ha.s(x) is not None for x in ("climate.hk_links", "sensor.hk_links_ventil_offnungsgrad", "sensor.wandfuehler_rel_luftfeuchte", "switch.steckdose_alt",
                                             "sensor.steckdose_neu_leistung", "climate.regler_zigbee")), "Testgeräte mit je mehreren Entitäten vorhanden",
           str(sorted(z["entity_id"] for z in ha.rest("GET", "/api/states") if any(w in z["entity_id"] for w in ("hk_", "regler", "steckdose", "fuehler")))))

    def bt_anlegen(name, regler, fuehler, feuchte=None):
        def vorgabe(sch):
            w = {}
            for f in sch["data_schema"]:
                v = f.get("default", (f.get("description") or {}).get("suggested_value"))
                if v is not None:
                    w[f["name"]] = v
            return w
        basis = "/api/config/config_entries/flow"
        r = ha.rest("POST", basis, {"handler": "better_thermostat"})
        while r["type"] == "form":
            w = vorgabe(r)
            if r["step_id"] == "user":
                w |= {"name": name, "thermostat": regler, "temperature_sensor": fuehler} | ({"humidity_sensor": feuchte} if feuchte else {})
            else:
                w |= {"calibration": "target_temp_based", "calibration_mode": "heating_power_calibration", "no_off_system_mode": True, "child_lock": True}
            assert not r.get("errors"), r["errors"]
            r = ha.rest("POST", f"{basis}/{r['flow_id']}", w)
        return r
    r1 = bt_anlegen("BT Echt", ["climate.hk_links", "climate.hk_rechts"], "sensor.wandfuehler_temperatur", "sensor.wandfuehler_rel_luftfeuchte")
    pruefe(r1["type"] == "create_entry" and ha.warte(lambda: ha.s("climate.bt_echt") in ("heat", "off"), 60), "Echtes Better Thermostat 2.0.1 mit zwei Heizkörpern läuft", str(ha.s("climate.bt_echt")))

    r = ha.ablauf({
        "user": geraete("Wohnzimmer") | {"bt": "climate.bt_echt", "raumfuehler": "sensor.wandfuehler_temperatur"},
        "funktionen": funktionen(profile=["komfort"], zeitquelle="phasen", fenster_modus="eigen", klima=True, pv=True),
        "profil": profil(22, 16, (ALLE, "06:00:00", "22:00:00")),
        "fenster": {"fensterkontakte": ["binary_sensor.kontakt_alt_kontakt"]},
        "werte": {"frostschutz": 5, "aussensperre": 20},
        "klima_sender": {"klima_sender": "remote.broadlink_wohnzimmer"},
        "klima": {"ir_geraet": "klima", "ir_pruefen": False, "befehl_kuehlen": "power_{stufe}", "befehl_zusatz": "", "befehl_aus": "power_off",
                  "stufe_min": 16, "stufe_max": 23, "luefter": "", "klima_steckdose": "switch.steckdose_alt", "laeuft_ab_w": 15},
        "lernen_auswahl": {"befehle": [], "testen": [], "ueberschreiben": False},
        "pv": lambda sch: {
            "pv_sender": "remote.broadlink_wohnzimmer", "befehl_heizen": "heizen_{stufe}", "heiz_stufe_min": 24, "heiz_stufe_max": 24, "pv_heizstufe": 24,
            "befehl_heizen_aus": "heizen_24_off", "heiz_anlernen": "vorhanden", "pv_trvs": ["climate.hk_links", "climate.hk_rechts"],
            "pv_ventile": next(f.get("default") for f in sch["data_schema"] if f["name"] == "pv_ventile"),
            "soc": "sensor.energie_soc", "netz": "sensor.energie_netz", "akku_leistung": "sensor.energie_akku", "pv_leistung": "sensor.energie_pvl",
            "verbrauch": "sensor.energie_last", "zeitstempel_attribut": "", "start_leistung": 1000, "soc_start": 95, "soc_halten": 85, "pv_ziel": 24},
        "bestaetigen": {"bestaetigt": True}})
    time.sleep(3)
    vl, vr = "sensor.hk_links_ventil_offnungsgrad", "sensor.hk_rechts_ventil_offnungsgrad"
    pruefe(r["type"] == "create_entry" and inp("pv").get("ventile") == [vl, vr] and inp("klima").get("klima_leistung") == "sensor.steckdose_alt_leistung"
           and inp("pv").get("klima_leistung") == "sensor.steckdose_alt_leistung", "Raum mit Klima, Steckdose und PV-Heizen eingerichtet; Ventil- und Leistungssensoren automatisch gefunden",
           f"{r.get('type')} {r.get('errors')} {r.get('verlauf')}")
    ha.ablauf({"user": geraete("Nebenraum") | {"bt": "climate.bt_buero", "raumfuehler": "sensor.wandfuehler_temperatur"},
               "funktionen": funktionen(profile=["komfort"], zeitquelle="phasen", fenster_modus="eigen"), "profil": profil(21, 16, (ALLE, "06:00:00", "22:00:00")),
               "fenster": {"fensterkontakte": ["binary_sensor.kontakt_alt_kontakt"]}, "werte": {"frostschutz": 5, "aussensperre": 20}, "bestaetigen": {"bestaetigt": True}})
    ha.rest("POST", "/api/config/automation/config/fremde_automation", {
        "alias": "Fremde Automation", "mode": "single", "triggers": [{"trigger": "state", "entity_id": vl}], "conditions": [],
        "actions": [{"action": "switch.turn_on", "target": {"entity_id": "switch.steckdose_alt"}}]})
    time.sleep(3)

    # ------------------------------------------------------------------ 1. gleiche Bauart
    titel("1. Heizkörperthermostat gleicher Bauart: Better Thermostat, PV-Heizen und Ventilsensor in einem Schritt")
    r, s1, s2, s3 = tausch("climate.hk_links", "climate.hk_ersatz")
    time.sleep(3)
    marken = {o["value"]: o["label"] for o in s1["data_schema"][0]["selector"]["select"]["options"]}
    pruefe("zusammen mit: Ventil-Öffnungsgrad" in marken["climate.hk_links"] and "zusammen mit: Rel. Luftfeuchte" in marken["sensor.wandfuehler_temperatur"]
           and "zusammen mit: Leistung" in marken["switch.steckdose_alt"], "Geräteliste nennt die zugehörigen Sensoren (Ventil, Feuchte, Leistung)", str(marken))
    pruefe([f["name"] for f in s2["data_schema"]] == ["neu", "zugehoerige"] and vl in s2["description_placeholders"]["zugehoerig"],
           "Seite „Neues Gerät“ zeigt, was automatisch mitgetauscht wird", str(s2["description_placeholders"]))
    ve = "sensor.hk_ersatz_ventil_offnungsgrad"
    pruefe(r.get("reason") == "geraet_fertig" and s3 is None and inp("pv")["heizkoerper"] == ["climate.hk_ersatz", "climate.hk_rechts"] and inp("pv")["ventile"] == [ve, vr],
           "PV-Heizen: Heizkörper UND Ventilsensor ersetzt, ohne Rückfrage; der zweite Heizkörper bleibt", f"{r.get('reason')} {inp('pv')['heizkoerper']} {inp('pv')['ventile']}")
    pruefe(ha.warte(lambda: trvs() == ["climate.hk_ersatz", "climate.hk_rechts"]) and all(t["advanced"]["no_off_system_mode"] and t["advanced"]["child_lock"] for t in bt()["thermostat"])
           and ha.warte(lambda: ha.s("climate.bt_echt") in ("heat", "off")), "Better Thermostat: Heizkörper ersetzt, Einstellungen bleiben („Mindesttemperatur statt Aus“)", str(bt()["thermostat"]))
    pruefe(ha.warte(lambda: a_raum()["pv_trvs"] == ["climate.hk_ersatz", "climate.hk_rechts"] and a_raum()["pv_ventile"] == [ve, vr]), "Gespeicherte Raumdaten ebenfalls ersetzt")
    pruefe("Automation „Fremde Automation“" in text(r) and "Heizung Wohnzimmer“" not in text(r).split("Außerhalb")[-1] and f"{vl} → {ve}" in text(r),
           "Abschlussmeldung: mitgetauschte Sensoren und fremde Automation, die noch das alte Gerät verwendet", text(r))

    # ------------------------------------------------------------------ 2. andere Bauart ohne Ventilsensor
    titel("2. Heizkörperthermostat anderer Bauart (andere Integration, kein Ventilsensor)")
    r, _, _, s3 = tausch("climate.hk_ersatz", "climate.regler_zigbee")
    time.sleep(4)
    pruefe(s3 is not None and "keinen solchen Sensor" in s3["description_placeholders"]["liste"] and ve in s3["description_placeholders"]["liste"],
           "Kein Ventilsensor am neuen Gerät: Rückfrage; Spannungswerte „Valve … voltage“ (mV) werden nicht als Ventil angeboten", str(s3 and s3["description_placeholders"]))
    pruefe(r.get("reason") == "geraet_fertig" and inp("pv")["heizkoerper"] == ["climate.regler_zigbee", "climate.hk_rechts"] and inp("pv")["ventile"] == [vr],
           "Leer gelassen → alter Ventilsensor aus PV-Heizen entfernt (PV-Heizen wäre sonst dauerhaft blockiert)", f"{inp('pv')['ventile']} {text(r)}")
    ok = ha.warte(lambda: trvs() == ["climate.regler_zigbee", "climate.hk_rechts"])
    t0, t1 = bt()["thermostat"]
    pruefe(ok and t0["integration"] == "hz_funk_b" and t0["advanced"]["no_off_system_mode"] is True and t0["advanced"]["child_lock"] is True
           and t0["advanced"]["calibration_mode"] == "heating_power_calibration" and t1["integration"] == "hz_funk_a" and t1["advanced"]["child_lock"] is True and "⚠" not in text(r),
           "Better Thermostat übernimmt die andere Bauart über seinen eigenen Dialog; „Mindesttemperatur statt Aus“ und Kindersicherung mitgenommen", f"{t0} {text(r)}")
    b = bt()
    pruefe(b["temperature_sensor"] == "sensor.wandfuehler_temperatur" and b["humidity_sensor"] == "sensor.wandfuehler_rel_luftfeuchte"
           and b["window_sensors"] == "input_boolean.hz_wohnzimmer_fensterstatus" and ha.warte(lambda: ha.s("climate.bt_echt") in ("heat", "off")),
           "Fühler, Feuchte und Fenstersensor im Better Thermostat unverändert; es läuft wieder", str({k: b.get(k) for k in ("temperature_sensor", "humidity_sensor", "window_sensors")}))
    ha.dienst("climate.set_temperature", entity_id="climate.bt_echt", temperature=23)
    pruefe(ha.warte(lambda: (ha.attr("climate.regler_zigbee", "temperature") or 0) > 20, 40), "Der neue Heizkörperregler bekommt Sollwerte vom Better Thermostat", str(ha.attr("climate.regler_zigbee", "temperature")))

    # PV-Heizen mit diesem Regler: ohne eigenen Ventilsensor zählt die Solltemperatur (Better Thermostat stellt ihn mit „Mindesttemperatur statt Aus“ auf 4 °C)
    gesendet = lambda: ha.attr("remote.broadlink_wohnzimmer", "gesendet") or []  # noqa: E731
    ha.auto_aendern("hz_wohnzimmer_pv", start_bestaetigung=1, max_energie_alter=1800)
    n = len(gesendet())
    for x in ("pv_ir_geprueft", "pv_heizfreigabe"):
        ha.dienst("input_boolean.turn_on", entity_id=f"input_boolean.hz_wohnzimmer_{x}")
    zu = ha.warte(lambda: ha.s("climate.bt_echt") == "off", 120)
    geschlossen = ha.warte(lambda: (ha.s("climate.regler_zigbee"), ha.attr("climate.regler_zigbee", "temperature")) == ("heat", 4), 40)
    pruefe(zu and geschlossen, "PV-Start: Better Thermostat schließt den Regler anderer Bauart mit 4 °C (nicht „aus“ mit gemeldeten 7 °C)",
           f"BT {ha.s('climate.bt_echt')} · {ha.s('climate.regler_zigbee')} {ha.attr('climate.regler_zigbee', 'temperature')} · {ha.s('input_text.hz_wohnzimmer_pv_status')}")
    pruefe(ha.warte(lambda: "heizen_24" in gesendet()[n:], 90), "PV-Heizen startet mit diesem Regler: Heizkörper gelten als geschlossen, Klimaanlage bekommt „heizen_24“",
           f"{gesendet()[n:]} · {ha.s('input_text.hz_wohnzimmer_pv_status')}")
    ha.dienst("input_boolean.turn_off", entity_id="input_boolean.hz_wohnzimmer_pv_heizfreigabe")
    pruefe(ha.warte(lambda: "heizen_24_off" in gesendet()[n:], 40) and ha.warte(lambda: ha.s("climate.bt_echt") == "heat" and ha.attr("climate.regler_zigbee", "temperature") > 5, 90),
           "PV-Freigabe aus → Klimaanlage aus, der Regler heizt wieder nach Plan", f"{gesendet()[n:]} · {ha.s('climate.bt_echt')} {ha.attr('climate.regler_zigbee', 'temperature')}")

    r, _, _, s3 = tausch("climate.regler_zigbee", "climate.regler_ventil_aus", zugehoerige=False)
    pruefe(r.get("reason") == "geraet_fertig" and s3 is None and ha.warte(lambda: trvs()[0] == "climate.regler_ventil_aus"),
           "Ohne „Zugehörige Sensoren“ → nur der Heizkörper, keine Rückfrage", f"{r.get('reason')} {trvs()}")
    r, _, _, s3 = tausch("climate.hk_rechts", "climate.hk_links")
    pruefe(ha.warte(lambda: trvs() == ["climate.regler_ventil_aus", "climate.hk_links"]) and inp("pv")["ventile"] == [vl], "Zweiter Heizkörper mit Ventilsensor getauscht", str(inp("pv")["ventile"]))

    # ------------------------------------------------------------------ 3. unpassende Auswahl
    titel("3. Unpassende Auswahl wird abgefangen, bevor etwas geändert wird")
    for neu, fehler, was in (("climate.hk_links", "geraet_gleich", "dasselbe Gerät"), ("climate.bt_echt", "geraet_ist_bt", "ein Better Thermostat als Heizkörper"),
                             ("climate.regler_ventil_aus", "geraet_belegt", "ein schon verwendeter Heizkörper")):
        vorher = (inp("pv"), trvs())
        r, _, s2, _ = tausch("climate.hk_links", neu)
        pruefe(r["type"] == "abgebrochen" and (s2.get("errors") or {}).get("base") == fehler and (inp("pv"), trvs()) == vorher, f"Abgelehnt: {was}", str(s2.get("errors")))

    # ------------------------------------------------------------------ 4. Steckdose
    titel("4. Steckdose der Klimaanlage: Schalter und Leistungssensor in Klimaautomatik und PV-Heizen")
    r, _, _, s3 = tausch("switch.steckdose_alt", "switch.steckdose_neu")
    time.sleep(2)
    soll = ("switch.steckdose_neu", "sensor.steckdose_neu_leistung")
    pruefe(r.get("reason") == "geraet_fertig" and s3 is None and all((x.get("klima_steckdose"), x.get("klima_leistung")) == soll for x in (inp("klima"), inp("pv"))),
           "Beide Automationen: neue Steckdose und ihr Leistungssensor (W), nicht Scheinleistung oder Tagesmittel", str((inp("klima").get("klima_leistung"), inp("pv").get("klima_leistung"))))
    pruefe(ha.warte(lambda: (a_raum()["klima_steckdose"], a_raum()["klima_leistung"]) == soll), "Gespeicherte Raumdaten ebenfalls ersetzt")

    # ------------------------------------------------------------------ 5. Raumfühler, mehrere Räume
    titel("5. Raumfühler (zwei Räume): Temperatur und Feuchte")
    r, _, s2, s3 = tausch("sensor.wandfuehler_temperatur", "sensor.fuehler_zigbee_temperatur")
    time.sleep(3)
    pruefe(r.get("reason") == "geraet_fertig" and s3 is None and "alle_raeume" in [f["name"] for f in s2["data_schema"]] and inp("pv")["raumfuehler"] == "sensor.fuehler_zigbee_temperatur"
           and inp("raumheizung", "nebenraum").get("raumfuehler") == "sensor.fuehler_zigbee_temperatur", "Temperaturfühler in PV-Heizen und in beiden Räumen ersetzt", text(r))
    pruefe(ha.warte(lambda: (bt()["temperature_sensor"], bt()["humidity_sensor"]) == ("sensor.fuehler_zigbee_temperatur", "sensor.fuehler_zigbee_luftfeuchtigkeit")),
           "Better Thermostat: Temperatur und Luftfeuchte vom neuen Fühler", str((bt()["temperature_sensor"], bt()["humidity_sensor"])))
    r, _, _, _ = tausch("sensor.fuehler_zigbee_temperatur", "sensor.wandfuehler_temperatur", zugehoerige=False)
    pruefe(ha.warte(lambda: (bt()["temperature_sensor"], bt()["humidity_sensor"]) == ("sensor.wandfuehler_temperatur", "sensor.fuehler_zigbee_luftfeuchtigkeit")),
           "Häkchen „Zugehörige Sensoren“ aus → nur die eine Entität getauscht", str((bt()["temperature_sensor"], bt()["humidity_sensor"])))
    r, _, _, s3 = tausch("sensor.fuehler_zigbee_luftfeuchtigkeit", "sensor.wandfuehler_rel_luftfeuchte")
    pruefe(ha.warte(lambda: bt()["humidity_sensor"] == "sensor.wandfuehler_rel_luftfeuchte") and s3 is None, "Einzelner Feuchtesensor getauscht")

    # ------------------------------------------------------------------ 6. Fensterkontakt, deaktivierter Sensor, Rückbau bei Fehler
    titel("6. Fensterkontakt in zwei Räumen; neuer und deaktivierter Ventilsensor")
    r, _, _, _ = tausch("binary_sensor.kontakt_alt_kontakt", "binary_sensor.kontakt_neu_contact")
    time.sleep(2)
    pruefe(inp("raumheizung")["fensterkontakte"] == ["binary_sensor.kontakt_neu_contact"] == inp("raumheizung", "nebenraum")["fensterkontakte"], "Fensterkontakt in beiden Räumen ersetzt", text(r))
    aus = "sensor.regler_ventil_aus_valve_position"

    def register(eid):
        return next(x for x in ha.befehl("config/entity_registry/list") if x["entity_id"] == eid)
    tausch("climate.regler_ventil_aus", "climate.regler_zigbee")
    ha.warte(lambda: trvs()[0] == "climate.regler_zigbee")
    r, _, _, _ = tausch("climate.regler_zigbee", "climate.hk_ersatz")
    pruefe(ha.warte(lambda: trvs()[0] == "climate.hk_ersatz") and inp("pv")["ventile"] == [vl, ve] and "ergänzt" in text(r) and ha.warte(lambda: a_raum()["pv_ventile"] == [vl, ve]),
           "Alter Regler ohne, neuer mit Ventilsensor: in PV-Heizen ergänzt", f"{inp('pv')['ventile']} {text(r)}")
    vorher = register(aus)["disabled_by"]
    r, _, _, s3 = tausch("climate.hk_links", "climate.regler_ventil_aus")
    pruefe(vorher == "integration" and s3 is None and inp("pv")["ventile"] == [aus, ve] and register(aus)["disabled_by"] is None and "jetzt eingeschaltet" in text(r),
           "Deaktivierter Ventilsensor am neuen Gerät: ohne Rückfrage eingetragen und automatisch aktiviert, Meldung nennt es", f"{vorher} → {register(aus)['disabled_by']} {inp('pv')['ventile']} {text(r)}")
    pruefe(ha.warte(lambda: ha.s(aus) == "0", 60), "Der aktivierte Ventilsensor liefert nach dem Neuladen durch Home Assistant Werte", str(ha.s(aus)))
    r, _, _, s3 = tausch("climate.hk_ersatz", "climate.regler_zigbee", zugehoerig={"zu_1": vl})
    pruefe(s3 is not None and inp("pv")["ventile"] == [aus, vl], "Selbst gewählter Ersatz auf der Seite „Zugehörige Sensoren“ wird eingetragen", str(inp("pv")["ventile"]))
    pruefe(all(ha.s(f"automation.{x}") == "on" for x in ("heizung_wohnzimmer", "klima_wohnzimmer", "pv_heizen_wohnzimmer", "heizung_nebenraum")), "Alle Automationen laufen")
    zeilen = (ARBEIT / "hass.log").read_text(encoding="utf-8", errors="replace").splitlines()
    schlecht = [z for z in zeilen if ("heizung_universal" in z or "blueprint" in z.lower() or "emplate" in z) and (" ERROR " in z or " WARNING " in z)
                and "has not been tested" not in z]
    pruefe(not schlecht, "Keine Fehler oder Warnungen von Heizung Universal im Protokoll", " | ".join(z[:250] for z in schlecht[:4]))

    ok = sum(1 for e, _ in ERG if e)
    print(f"\nAbnahme Gerätetausch (echtes Better Thermostat): {ok}/{len(ERG)} Prüfungen bestanden")
    for e, t in ERG:
        if not e:
            print("   NICHT BESTANDEN:", t)
    sys.exit(0 if ok == len(ERG) else 1)


if __name__ == "__main__":
    main()
