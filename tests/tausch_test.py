#!/usr/bin/env python3
"""Gerätetausch in den Automationen: Ersetzen, Entfernen entbehrlicher Sensoren, Rückbau bei einem Fehler (ohne Home Assistant)."""
import copy
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "assistent"))
import raumassistent as ra  # noqa: E402
from ha_verbindung import HAFehler  # noqa: E402

START = {
    "heizung": {"alias": "Heizung", "use_blueprint": {"input": {"fensterkontakte": ["b.alt", "b.x"], "fenster_ausnahmen": ["b.alt"], "soll": 21}}},
    "klima": {"alias": "Klima", "use_blueprint": {"input": {"klima_steckdose": "switch.alt", "klima_leistung": "sensor.alt_w"}}},
    "pv": {"alias": "PV", "use_blueprint": {"input": {"heizkoerper": ["c.alt", "c.zwei"], "ventile": ["s.alt_v", "s.zwei_v"], "klima_leistung": "sensor.alt_w", "soc": "s.soc"}}}}


class Falsch:
    def __init__(self, defekt=None):
        self.cfg, self.defekt = copy.deepcopy(START), defekt

    def rest(self, methode, pfad, daten=None):
        aid = pfad.rsplit("/", 1)[1]
        if methode == "GET":
            return copy.deepcopy(self.cfg[aid])
        if aid == self.defekt:
            raise HAFehler("Speichern fehlgeschlagen")
        self.cfg[aid] = copy.deepcopy(daten)


def inp(ha, aid):
    return ha.cfg[aid]["use_blueprint"]["input"]


ha = Falsch()
g, b = ra.geraet_tauschen(ha, list(START), {"c.alt": "c.neu", "s.alt_v": None})
assert g == ["PV"] and b == [] and inp(ha, "pv")["heizkoerper"] == ["c.neu", "c.zwei"] and inp(ha, "pv")["ventile"] == ["s.zwei_v"]
g, b = ra.geraet_tauschen(ha, list(START), {"switch.alt": "switch.neu", "sensor.alt_w": None})
assert g == ["Klima", "PV"] and inp(ha, "klima") == {"klima_steckdose": "switch.neu"} and "klima_leistung" not in inp(ha, "pv")
g, b = ra.geraet_tauschen(ha, list(START), {"b.alt": "b.neu"})
assert g == ["Heizung"] and inp(ha, "heizung") == {"fensterkontakte": ["b.neu", "b.x"], "fenster_ausnahmen": ["b.neu"], "soll": 21}
g, b = ra.geraet_tauschen(ha, list(START), {"s.soc": None, "b.x": None})  # erforderlich: bleibt und wird gemeldet
assert g == [] and sorted(b) == ["b.x", "s.soc"]
ha = Falsch(defekt="pv")
try:
    ra.geraet_tauschen(ha, list(START), {"switch.alt": "switch.neu", "sensor.alt_w": "sensor.neu_w"})
    raise SystemExit("Fehler wurde verschluckt")
except HAFehler:
    pass
assert ha.cfg == START, "Rückbau unvollständig"
ha = Falsch()
g, _ = ra.geraet_tauschen(ha, list(START), {"c.zwei": "c.neu"}, ("c.zwei", "s.neu_v"))
assert g == ["PV"] and inp(ha, "pv")["heizkoerper"] == ["c.alt", "c.neu"] and inp(ha, "pv")["ventile"] == ["s.alt_v", "s.zwei_v", "s.neu_v"]
g, _ = ra.geraet_tauschen(ha, list(START), {"b.x": "b.y"}, ("c.fehlt", "s.neu2"))
assert g == ["Heizung"] and "s.neu2" not in inp(ha, "pv")["ventile"]
a = ra.a_tauschen({"pv_ventile": ["s.alt_v"], "klima_leistung": "sensor.alt_w", "bt": "c.bt", "x": 3}, {"s.alt_v": None, "sensor.alt_w": None})
assert a == {"pv_ventile": [], "klima_leistung": "", "bt": "c.bt", "x": 3}

# Blueprints nur speichern, wenn der einzelne Baustein wirklich älter ist (nicht, weil das Paket insgesamt eine höhere Version hat)
class Bp:
    def __init__(self, alt=()):
        self.gespeichert = []
        self.liste = {pfad: {"metadata": {"description": "Paketversion 0.9.0 · alt" if rolle in alt else
                                          f"Paketversion {ra.bp_version((ra.BP_ORDNER / Path(pfad).name).read_text(encoding='utf-8'))} · x"}} for rolle, pfad in ra.BP.items()}

    def befehl(self, typ, **d):
        if typ == "blueprint/list":
            return self.liste
        self.gespeichert.append(d["path"])


for alt, soll in (((), []), (("pv",), [ra.BP["pv"]])):
    ha = Bp(alt)
    x = ra.Ausfuehrung(ha, Path(tempfile.mkdtemp()), False)
    x.leise = True
    x.blueprints(None, list(ra.BP))
    assert ha.gespeichert == soll, (alt, ha.gespeichert)
print("   ALLE OK")
