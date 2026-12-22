"""English UI texts (translations/en.json). Same structure and placeholders as TEXTE in paket_bauen.py.

paket_bauen.py compares both dictionaries before writing: every key and every {placeholder} must exist in both languages.
Names of helpers, automations, blueprints and dashboard cards created by the integration stay German
(e.g. profiles „Komfort“, „Übergang“, „Urlaub“, „Sommer“, „Aus“ and the automation „Heizung <room>“).
"""
import json

LERNEN = {
    "lernen_auswahl": {
        "title": "IR commands – choose per command",
        "description": ("Room **{raum}** · IR transmitter `{sender}` · device name `{geraet}`\n\n{stand}\n\n"
                        "These commands belong to this room and this transmitter only. For each command:\n"
                        "- **not ticked** = use the existing command (nothing is sent and nothing is learned)\n"
                        "- **“learn again”** = learn the command via this transmitter with `remote.learn_command` and test it afterwards\n"
                        "- **“test”** = send the existing command once with `remote.send_command`\n\n"
                        "Many air conditioners send their **complete state** (mode, temperature, fan) with every key press. In that case, set up the "
                        "remote control so that the last key press produces exactly the desired state."),
        "data": {"befehle": "Learn again", "testen": "Send existing command as a test",
                 "ueberschreiben": "Existing commands may be replaced by learning"},
        "data_description": {"ueberschreiben": "Without this tick, no existing command is changed."}},
    "lernen": {
        "title": "Learn command {nr} of {anzahl}",
        "description": ("**{befehl}** – {bedeutung}\n\n1. Prepare the remote control (one step before the desired state).\n"
                        "2. Choose “Learn now” below and click **Submit**.\n"
                        "3. As soon as the lamp on IR transmitter `{sender}` lights up: point the remote control at the transmitter and press the key (within 30 seconds).\n\n"
                        "The Home Assistant action `remote.learn_command` is used."),
        "data": {"aktion": "Action"}},
    "lernen_test": {
        "title": "Test command",
        "description": ("**{befehl}** ({bedeutung}) {herkunft}.\n\nTest the command with the action `remote.send_command` via `{sender}` and check "
                        "whether the air conditioner in room **{raum}** responds correctly – this makes sure the command belongs to the right room.\n\n{status}"),
        "data": {"aktion": "Action"}},
}
KARTE = {
    "dashboard": {"title": "Dashboard card – dashboards",
                  "description": ("Which dashboards should the room card be added to? Several can be selected. For each selected dashboard you then choose "
                                  "view, section, position and design – the card is styled to match the existing cards."),
                  "data": {"dashboards": "Dashboards"}},
    "ansicht": {"title": "{dashboard} – view", "description": ("In which view of **{dashboard}** should the card be placed?\n\n"
                                                               "★ = this view already contains room cards (preselected)."), "data": {"ansicht": "View"}},
    "platz": {"title": "{dashboard} – section",
              "description": ("Layout of view **{ansicht}** (★ = room cards are already here):\n\n{uebersicht}\n\n"
                              "Choose the section for the card. Recommended sections are listed first and preselected; "
                              "any other section works as well – including stacks, grids and tabdeck tabs."),
              "data": {"platz": "Section"}},
    "position": {"title": "{dashboard} – position and design",
                 "description": ("**{ansicht} › {platz}**\n\n{bild}\n\nSuggested design (detected from the existing cards): **{erkannt}**. "
                                 "The card can be moved later in the dashboard editor or placed again via “Configure”."),
                 "data": {"position": "Card position", "design": "Card design"}},
}
FEHLER = {
    "kein_profil": "Please select at least one heating profile.",
    "pflichtfeld": "Please select the required devices or sensors – or choose “Back to the previous step” below.",
    "pv_braucht_klima": "PV surplus heating requires the air conditioning automation of this room.",
    "heizstufe_bereich": "The heating level for PV heating must be between “Heating levels from” and “Heating levels to”.",
    "pv_braucht_ir": "PV surplus heating requires an air conditioner with an IR transmitter or a climate device in Home Assistant (a smart plug cannot switch it to heating).",
    "thermostat_heizt_nicht": "This device has no heating mode. Please select the thermostat that controls the heating of this room.",
    "klimageraet_ist_thermostat": "This is already the heating thermostat of this room. Please select the climate device or the IR transmitter of the air conditioner.",
    "klimageraet_kuehlt_nicht": "This device has no “cool” mode. Please select the climate device or the IR transmitter of the air conditioner.",
    "klimageraet_heizt_nicht": "This climate device cannot heat, so PV surplus heating is not possible. Please go back and switch off PV surplus heating.",
    "zeit_gleich": "Start and end of a heating period must not be the same.",
    "absenk_hoeher": "The setback temperature must not be higher than the target temperature.",
    "kein_tag": "Please select at least one weekday.",
    "zu_viele": "All appointments of this type are already used for this profile (at most 4, in the summer profile 2).",
    "stufen": "The lowest level must not be higher than the highest level.",
    "sender_nicht_bereit": "The IR transmitter or climate device is not switched on or not reachable (state: {fehler}).",
    "senden_fehlgeschlagen": "The command could not be sent: {fehler}",
    "lernen_fehlgeschlagen": "Learning failed: {fehler}",
    "ueberschreiben": "At least one selected command already exists in the transmitter. To replace it, tick the box – or deselect the command.",
    "nicht_bestaetigt": "Please confirm the creation.",
    "kein_dashboard": "Please select at least one dashboard.",
    "bt_belegt": "This thermostat is already controlled by room “{belegt}” of this integration. Please remove that room first.",
    "geraet_gleich": "This is the same device. Please select the new device.",
    "geraet_ist_bt": "This is a Better Thermostat itself. Please select the radiator thermostat that is mounted on the radiator.",
    "geraet_belegt": "This radiator thermostat is already used in a Better Thermostat. Please remove it there first or select another one.",
    "alt_pv_laeuft": "Nothing was created and nothing was changed: {fehler}",
    "anlegen_fehlgeschlagen": "Creation failed – everything created so far has been removed again. Cause: {fehler}",
}
ABBRUCH = {
    "already_configured": "This room is already configured.",
    "keine_ansicht": "This dashboard has no view.",
    "vorschau_fehlgeschlagen": "Home Assistant could not be read: {fehler}",
    "funktionen_fertig": "Functions changed:\n{liste}\n\nErrors while cleaning up: {fehler}",
    "aendern_fehlgeschlagen": "Functions not changed – the previous state has been restored. Cause: {fehler}",
    "nichts_geaendert": "No function was changed – nothing to do.",
    "alte_karten_fertig": "Removed (dashboards backed up beforehand):\n{liste}\n\nNot removed: {fehler}",
    "keine_alten_karten": "No cards of this room's previous control were found in the dashboards.",
    "keine_auswahl": "No card selected – nothing removed.",
    "geraet_fertig": "{alt} was replaced by {neu}.{weitere}\n\n**Changed in:**\n{liste}{hinweis}",
    "geraet_fehlgeschlagen": "The device was not replaced – the automations of this room are back in their previous state. Cause: {fehler}",
    "keine_klima": "No air conditioning automation is set up for this room.",
    "ir_fertig": "IR learning finished. Learned commands: {anzahl}.{freigabe}",
    "keine_klima_ir": ("No air conditioner with an IR transmitter is set up for this room. A climate device in Home Assistant is controlled directly, so there is nothing "
                       "to learn. For an air conditioner on a switchable smart plug, the plug itself is the actuator (this room's automation “Klima …”, e.g. “Klima Wohnzimmer”)."),
    "standort_fertig": "{stand}\n\nChanged:\n{liste}",
    "standort_fehlgeschlagen": "Heating by location was not changed – the previous state has been restored. Cause: {fehler}",
    "steckdose_fertig": "{stand}\n\nChanged automations:\n{liste}",
    "steckdose_fehlgeschlagen": "The air conditioner's smart plug was not changed: {fehler}",
    "karte_fertig": "The room card was placed again (number of dashboards: {anzahl}).",
    "alt_zurueck_fertig": "The previous control is switched on again, the new control of this room is paused. Messages: {fehler}",
    "alt_neu_fertig": "The new control is active again, the previous control has been switched off and marked again.",
    "alt_geloescht": "The previous control was deleted. Backup: {datei}. Messages: {fehler}",
}
TEXTE = {
    "title": "Heizung Universal",
    "config": {
        "step": {
            "user": {
                "title": "Set up room – devices",
                "description": ("Sets up heating control for one room. At the end, all required helpers, schedules, automations "
                                "(from the three blueprints) and the dashboard card are created automatically. Existing automations are not changed."),
                "data": {"raum_name": "Room name", "bt": "Thermostat of the room", "raumfuehler": "External room temperature sensor (optional)",
                         "aussen": "Outdoor temperature", "haus_aus": "Global “heating off” switch (optional)"},
                "data_description": {"bt": ("Recommended: the room's Better Thermostat – it keeps controlling the radiator thermostats itself. Any other thermostat "
                                            "that can heat in Home Assistant works as well (any brand)."),
                                     "raumfuehler": "Leave empty to use the temperature measured by the thermostat."}},
            "funktionen": {
                "title": "Room {raum} – functions",
                "description": "All additional functions are fully included and switched off by default. Only the helpers needed by the selected functions are created.",
                "data": {"profile": "Heating profiles (always included as well: Sommer and Aus)", "sommer_heizen": "Heat at times in the Sommer profile (otherwise frost protection)",
                         "zeitquelle": "Heating times", "fenster_modus": "Window monitoring", "boost": "Heating boost",
                         "vorheizen": "Predictive pre-heating before heating starts", "mindest": "Reach a minimum temperature at fixed times",
                         "zieltermin": "Reach a target temperature at fixed times", "klima": "Air conditioning automation", "klima_art": "Type of air conditioner",
                         "pv": "PV surplus heating via the air conditioner", "karte": "Create and place a dashboard card"}},
            "profil": {
                "title": "Profile {profil} ({nr} of {anzahl})",
                "description": ("Each profile has three independent day schedules – Monday to Friday, Saturday, Sunday – each with up to three heating periods. "
                                "Within an enabled heating period the target temperature applies, otherwise the setback temperature. {art}\n\n"
                                "If the end is before the start, the heating period runs past midnight."),
                "data": {"soll": "Target temperature", "absenk": "Setback temperature",
                         "vh": "Pre-heat predictively before every heating start", "vh_temp": "Minimum temperature to be reached when heating starts"},
                "sections": {tag: {"name": "{profil} – " + name,
                                   "data": {f"heizphase_{i}_{feld}": f"Heating period {i} – {text}" for i in (1, 2, 3)
                                            for feld, text in (("verwenden", "use"), ("beginn", "start"), ("ende", "end"))}}
                             for tag, name in (("montag_bis_freitag", "Monday to Friday"), ("samstag", "Saturday"), ("sonntag", "Sunday"))}},
            "fenster": {
                "title": "Windows",
                "description": ("The room heating maintains this room's window status from the contacts (if a contact becomes unavailable, its last "
                                "state is kept for 10 minutes, then heating is released and a one-time notification is sent). {reaktion} The air conditioner and "
                                "PV heating use the same window status – contacts are later replaced in one place only (automation “Heizung …” or "
                                "“Configure → Replace a device”). {herkunft}"),
                "data": {"fensterkontakte": "Window contacts of the room", "fenster_ausnahmen": "Contacts that do not pause the air conditioner and PV heating (e.g. balcony door)"},
                "data_description": {"fenster_ausnahmen": "These contacts only pause the heating. Leave empty if all contacts should also pause air conditioning and PV."}},
            "fenster_extern": {"title": "Windows", "description": "The window status of the other room is also entered in Better Thermostat as window sensor.",
                               "data": {"fensterstatus_extern": "Window status helper of the other room"}},
            "werte": {
                "title": "Basic values",
                "data": {"frostschutz": "Frost protection temperature (profile Aus, locks)", "aussensperre": "No heating from outdoor temperature (0 = no lock)",
                         "boost_dauer": "Boost duration", "vorheizen_max": "Maximum lead time for pre-heating and appointments",
                         "waermeerzeuger": "Operating state of the heat source (optional)", "mindest_halten": "Keep the minimum temperature after the appointment",
                         "zieltermin_halten": "Keep the target temperature after the appointment"},
                "data_description": {"waermeerzeuger": "For example the operating state of the heating circuit (heat pump or boiler). In reduced operation a longer lead time is assumed."}},
            "termin": {
                "title": "Minimum and target temperature appointments",
                "description": ("The temperature should be reached at the selected time. To achieve this, the setpoint is raised in time (never lowered). "
                                "Up to 4 appointments per type and profile are possible, also several on the same day. All appointments can be changed later in the blueprint.\n\nEntered so far:\n{liste}"),
                "data": {"art": "Type", "profil": "Applies in heating profile", "tage": "Weekdays", "zeit": "Time at which the temperature should be reached",
                         "temp": "Temperature", "weiterer": "Enter another appointment afterwards"}},
            "klima_sender": {
                "title": "Air conditioner in room {raum} – IR transmitter or climate device",
                "description": ("How is the air conditioner **of this room** controlled?\n\n"
                                "- **Climate device:** the air conditioner itself is integrated in Home Assistant (e.g. via Wi-Fi). Nothing has to be learned.\n"
                                "- **IR transmitter:** e.g. the Broadlink in the living room or the one in the bedroom.\n\n"
                                "PV surplus heating automatically uses the same choice.\n\n{grund}\n\nWith an IR transmitter: on the next page the integration reads which commands the "
                                "previous control sent via this transmitter and which are already learned there, and pre-fills everything. "
                                "Nothing is sent and nothing is learned in the process.\n\n{fehler}"),
                "data": {"klima_sender": "Climate device or IR transmitter"}},
            "klima_geraet": {
                "title": "Climate device in room {raum}",
                "description": ("**{geraet}** is controlled directly (cooling, heating, off and temperature) – without a remote control and without learning.\n\n"
                                "Which temperature range may be used for cooling?"),
                "data": {"stufe_min": "Lowest cooling temperature", "stufe_max": "Highest cooling temperature"},
                "data_description": {"stufe_min": "Pre-filled with what the climate device allows."}},
            "klima": {
                "title": "Air conditioner in room {raum} – IR commands",
                "description": ("IR transmitter `{sender}`. **Detected:**\n{erkennung}\n\n"
                                "The fields are pre-filled accordingly – usually just check and continue. {stufe} in the command name stands for the "
                                "temperature (power_{stufe} → power_20), {luefter} for the fan level. Several additional commands are separated by commas "
                                "and sent one after another, 1 s apart. Missing commands are learned with you in the next step; "
                                "existing ones are never replaced without your explicit consent."),
                "data": {"ir_geraet": "Device name of the IR commands in this transmitter", "ir_pruefen": "Check commands individually anyway (send as a test or learn again)",
                         "befehl_kuehlen": "Command name for cooling", "befehl_zusatz": "Additional commands after cooling (optional, comma-separated)", "befehl_aus": "Command name for off",
                         "stufe_min": "Lowest cooling temperature", "stufe_max": "Highest cooling temperature", "luefter": "Fan level (optional)",
                         "klima_fenster": "Window contacts that pause the air conditioner (optional)",
                         "befehl_heizen": "Command name for heating (complete state; used by PV surplus heating of this room)", "befehl_heizen_aus": "Command name for heating off",
                         "klima_steckdose": "Smart plug of the air conditioner (optional)", "klima_leistung": "Power measurement of the air conditioner (optional)",
                         "laeuft_ab_w": "Air conditioner counts as running from"},
                "data_description": {"luefter": "For example auto, low or high – only needed if the command names contain a fan level.",
                                     "klima_steckdose": ("Switchable smart plug with power metering in front of the air conditioner. It stays switched on permanently: "
                                                         "before every IR command it is switched on if necessary, and switched on again after being switched off by mistake – it is never switched off."),
                                     "klima_leistung": ("Leave empty: the power sensor of the same plug is used automatically. The control uses it to check "
                                                        "whether the air conditioner executed a command – otherwise it repeats once, then notifies."),
                                     "laeuft_ab_w": "Above the standby consumption (usually 1–3 W) and below the power of the fan alone.",
                                     "ir_geraet": "The transmitter stores this room's commands under this name (parameter “device”), e.g. klima.",
                                     "befehl_zusatz": "For example eco_{stufe} or eco_{stufe}, display_off – exactly as the previous control sent it.",
                                     "ir_pruefen": "Without the tick, the flow continues directly if all commands exist. Missing commands always lead to learning.",
                                     "befehl_heizen": "Leave empty if this room is not heated via the air conditioner."}},
            **LERNEN,
            "klima_schalter": {
                "title": "Air conditioner on a switchable smart plug – {raum}",
                "description": ("The plug only switches the air conditioner on and off; temperature and fan are set by the unit itself. Automatic mode: on when the room "
                                "is warmer than the target temperature plus the switch-on offset, off when it is cooler than the target minus the switch-off offset "
                                "(example: target 22 °C, +0.5 / −0.0 → on above 22.5 °C, off below 22.0 °C). “Manuell” on the card = continuous operation. "
                                "Everything can be changed later in the automation “Klima {raum}”."),
                "data": {"klima_schalter": "Switchable smart plug of the air conditioner", "klima_ziel_start": "Target temperature (initial value)",
                         "ein_ueber": "Switch on when warmer than target plus", "aus_unter": "Switch off when cooler than target minus",
                         "kuehl_profile": "Cooling allowed in the heating profiles", "anwesenheit": "Only cool when someone is present (person or switch, optional)",
                         "abwesend_aus": "When leaving, also set the air conditioning mode to Aus", "klima_fenster": "Window contacts that pause the air conditioner (optional)"},
                "data_description": {"kuehl_profile": "Default Sommer and Aus – so the air conditioner does not cool while the heating is heating.",
                                     "abwesend_aus": "After returning, the air conditioner is switched on again deliberately."}},
            "pv": {
                "title": "PV surplus heating",
                "description": ("Sequence: start on surplus with a full battery, close the radiators, the air conditioner heats, heat check, "
                                "pauses and safety release. All thresholds can be adjusted later in the blueprint.\n\n"
                                "**Heating commands** (IR transmitter only): They are sent via the air conditioner's IR transmitter (device name `{geraet}`). With {stufe} in the command name "
                                "there is one command per heating level, e.g. `heizen_22` … `heizen_28`; PV heating sends the selected heating level, which can "
                                "be changed later without learning again. “Check now” leads directly to learning the missing commands on exactly this "
                                "transmitter – each one is then sent once as a test.\n\n{uebernahme}\n\n{heiz_stand}\n\n{fehler}"),
                "data": {"pv_sender": "IR transmitter of the air conditioner (also sends the heating commands)", "befehl_heizen": "Command name for heating",
                         "heiz_stufe_min": "Heating levels from", "heiz_stufe_max": "Heating levels to", "pv_heizstufe": "Heating level for PV heating",
                         "befehl_heizen_aus": "Command name for heating off", "heiz_anlernen": "Heating commands",
                         "pv_raumfuehler": "Room temperature sensor", "pv_trvs": "Radiator thermostats of the room (closed before PV heating)",
                         "pv_ventile": "Valve position sensors (optional)", "pv_fenster": "Windows that block PV heating (optional)",
                         "soc": "Battery state of charge", "netz": "Grid export (positive = export)", "akku_leistung": "Battery power (positive = charging)",
                         "pv_leistung": "PV power", "verbrauch": "House consumption", "zeitstempel_attribut": "Timestamp attribute of the energy data (optional)",
                         "start_leistung": "Start from grid export", "soc_start": "Start from battery state of charge", "soc_halten": "Keep heating from battery state of charge",
                         "pv_ziel": "PV target temperature"}},
            **KARTE,
            "altsteuerung": {
                "title": "Previous control in room {raum}",
                "description": ("The previous control was found for this Better Thermostat (and the air conditioning transmitter, if any): **{anz_auto} automations**, "
                                "**{anz_skript} scripts** and **{anz_helfer} helpers**. On creation, the selected automations are switched off, the scripts "
                                "disabled and both marked with “(alt)” in their name; the selected helpers get “(alt)” in their display name. Nothing is "
                                "deleted – via “Configure” everything can be switched on again or deleted permanently after a test week.\n\n"
                                "**Other automations and scripts that use previous helpers of this room** (stay switched on):\n{abhaengig}\n\n"
                                "**Shared with other rooms** (stay unchanged):\n{gemeinsam}\n\n{warnungen}"),
                "data": {"abschalten": "Switch off or disable and append “(alt)”", "helfer": "Mark helpers with “(alt)”",
                         "umstellen": "Switch dependent automations and scripts to the new helpers"},
                "data_description": {"umstellen": "Only where an equivalent new helper exists (same options). The originals are backed up."}},
            "alte_karten": {
                "title": "Previous dashboard cards – {raum}",
                "description": ("These {anzahl} cards belong to this room's previous control (they use its scripts, automations or helpers). After the "
                                "switch-over their buttons no longer work. Ticked cards are removed – especially in nested dashboards this is "
                                "easier here than in the dashboard editor. Every affected dashboard is backed up first; “Switch the previous "
                                "control on again” puts the cards back in place. Cards that only show the thermostat and summary cards with other "
                                "rooms do not appear here."),
                "data": {"karten": "Remove these previous cards"}},
            "bestaetigen": {
                "title": "Create room {raum}",
                "description": ("The following will be created:\n\n**Automations**\n{automationen}\n\n**{anzahl} helpers**\n{helfer}\n\n**Dashboard card:** {karte}\n\n{hinweise}\n\n"
                                "The three blueprints are installed if needed. Existing automations, helpers and dashboard cards remain unchanged."),
                "data": {"bestaetigt": "Yes, create now", "aendern": "Or change something – back to"},
                "data_description": {"aendern": "All previous entries are kept and pre-filled. Afterwards you come back here."}},
        },
        "error": FEHLER,
        "abort": ABBRUCH,
        "create_entry": {"hinweis": "Room {raum} has been created and is running.\n\n⚠ {hinweis}"},
    },
    "options": {
        "step": {
            "init": {"title": "Adjust room", "menu_options": {"funktionen": "Change functions (e.g. boost, windows, profiles, add or remove air conditioning)",
                                                       "geraet": "Replace a device (e.g. broken window contact, thermostat, sensor, smart plug, Broadlink)",
                                                       "standort": "Set up, change or switch off heating by location (set back when everyone is away)",
                                                       "ir": "Learn (again) and test the air conditioner's IR commands",
                                                       "steckdose": "Set up or change the air conditioner's smart plug (always on, feedback via power)",
                                                       "alte_karten": "Remove previous dashboard cards of this room", "karte": "Place the dashboard card again (one or more dashboards, selectable design)",
                                                       "alt_zurueck": "Switch the previous control on again (pause the new control)",
                                                       "alt_neu": "Take over with the new control again (switch the previous one off again)",
                                                       "alt_loeschen": "Delete the previous control permanently"}},
            "alt_zurueck": {"title": "Switch the previous control on again",
                            "description": ("This previous control is switched on again, names without “(alt)”, scripts enabled again:\n{liste}\n\n"
                                            "In addition, {helfer} helper names are reset and {abhaengig} switched automations/scripts are restored to their original. "
                                            "The new control ({neu}) is switched off."),
                            "data": {"bestaetigt": "Yes, switch the previous control on again"}},
            "alt_neu": {"title": "Take over with the new control again",
                        "description": "The previous control is switched off and marked again:\n{liste}\n\nThe new control ({neu}) is switched on.",
                        "data": {"bestaetigt": "Yes, take over with the new control"}},
            "alt_loeschen": {"title": "Delete the previous control permanently",
                             "description": ("These automations and scripts will be deleted:\n{liste}\n\nEverything is backed up to files first "
                                             "(in this room's folder under `config/heizung_universal/`). Home Assistant cannot restore deleted items.\n\n"
                                             "**Helpers that are still used elsewhere** (not preselected):\n{verwendet}"),
                             "data": {"helfer": "Delete these helpers as well", "bestaetigt": "Yes, delete permanently"}},
            **LERNEN, **KARTE,
        },
        "error": FEHLER,
        "abort": ABBRUCH,
    },
}

# Configure → Change functions: the same steps as during setup
TEXTE["options"]["step"].update({k: TEXTE["config"]["step"][k] for k in ("profil", "fenster", "fenster_extern", "werte", "termin", "klima_sender", "klima", "klima_geraet", "klima_schalter", "pv")})
TEXTE["options"]["step"]["funktionen"] = dict(TEXTE["config"]["step"]["funktionen"], description=(
    "Newly selected functions only ask for their own settings afterwards; deselected functions are removed together with their helpers. "
    "What you changed in the automations yourself (devices, times, temperatures) is kept. The room cards are renewed in place. "
    "The type of heating times (day schedules or weekly schedule) cannot be switched here."))
TEXTE["options"]["step"]["alte_karten"] = TEXTE["config"]["step"]["alte_karten"]
TEXTE["options"]["step"]["steckdose"] = {
    "title": "Air conditioner smart plug – {raum}",
    "description": ("Switchable smart plug with power metering in front of the air conditioner. It stays **switched on permanently**: before every IR command it "
                    "is switched on if necessary (followed by a short start-up delay), and switched on again 1 minute after being switched off by mistake – "
                    "it is never switched off. With power metering, the control checks whether the air conditioner executed a command: otherwise it "
                    "repeats once, then shows a persistent notification.\n\nIt is entered in {automationen}. **Leave the plug empty = remove.** Check times and "
                    "“keep switched on permanently” are then found in these automations in the section “Stromversorgung und Rückmeldung” (power supply and feedback)."),
    "data": {"klima_steckdose": "Smart plug of the air conditioner", "klima_leistung": "Power measurement of the air conditioner", "laeuft_ab_w": "Air conditioner counts as running from"},
    "data_description": {"klima_leistung": "Leave empty: the power sensor of the same plug is used automatically.",
                         "laeuft_ab_w": "Above the standby consumption (usually 1–3 W) and below the power of the fan alone."}}
TEXTE["options"]["step"]["geraet"] = {"title": "{raum} – replace a device",
                                      "description": ("Which device should be replaced? Listed are all devices used by this room's automations "
                                                      "and its Better Thermostat (radiator thermostats, sensors, window contacts, smart plug, Broadlink …)."),
                                      "data": {"alt": "Old device"}}
TEXTE["options"]["step"]["geraet_neu"] = {
    "title": "New device",
    "description": ("Replaces **{alt}** (used in: {verwendet}) everywhere: in heating, air conditioning and PV heating and, if it is entered there, in "
                    "Better Thermostat. Settings and times are kept. For a radiator thermostat of a different type (e.g. Zigbee instead of Homematic IP), "
                    "Better Thermostat determines the calibration itself. If the Better Thermostat itself is replaced, the new one gets the same "
                    "window sensor.{zugehoerig}{andere}"),
    "data": {"neu": "New device", "zugehoerige": "Also replace the related sensors of the same device",
             "alle_raeume": "Also replace in all other rooms that use this device"},
    "data_description": {"zugehoerige": "For example valve sensor (PV heating), power of the smart plug (air conditioning, PV heating), humidity (Better Thermostat).",
                         "alle_raeume": "For example the energy sensors of the PV system or the outdoor sensor that every room uses."}}
TEXTE["options"]["step"]["geraet_zugehoerig"] = {
    "title": "Related sensors",
    "description": ("For these sensors of the old device, no unambiguous replacement was found on the new device (`{neu}`):\n\n{liste}\n\n"
                    "Please select the replacement. **Leave empty = remove the entry** – this is right if the new device has no such sensor: "
                    "PV heating then only checks the radiator's target temperature, and the air conditioning works without feedback via the power."),
    "data": {f"zu_{i}": f"Replacement for no. {i}" for i in range(1, 7)}}
TEXTE["options"]["step"]["standort"] = {
    "title": "Heating by location – {raum}",
    "description": ("Currently **{stand}**. When all selected people are away, the **setback temperature of the active profile** applies instead of the target "
                    "temperature (e.g. Komfort 22/17 °C → 17 °C). As soon as someone comes home, the heating schedule applies again.\n\n"
                    "- **Out and about:** only counts as away after the waiting time – short trips such as shopping change nothing.\n"
                    "- **Work, school …** (zones below): arrived there = away immediately. Left there = **on the way home**: heating follows the schedule again "
                    "at once; if nobody is home within the maximum duration, it is set back again.\n"
                    "- **No location** (e.g. phone switched off): the person's last known status stays.\n\n"
                    "Windows, boost, outdoor lock and the profiles Aus and Sommer take precedence. Only the automation “Heizung {raum}” is changed – "
                    "times, profiles and dashboard cards stay the same. **No person selected = switch off** (the two helpers are removed)."),
    "data": {"personen": "People of this room", "zonen": "Work, school and similar places", "wartezeit": "Out and about: set back after",
             "heimweg": "On the way home: at most", "klima": "Air conditioner follows the location"},
    "data_description": {"personen": "With several people, the temperature is only set back when all of them are away.",
                         "zonen": "All places of the selected people, e.g. work, school, sports club.",
                         "klima": ("The air conditioner on the smart plug only runs while someone is at home or on the way home "
                                   "(enters the helper “Anwesend” in the air conditioning automation; switching off restores the previous entry).")}}
TEXTE["options"]["step"]["aendern_bestaetigen"] = {
    "title": "Room {raum} – change functions",
    "description": ("{aenderungen}\n\nRoom cards that will be renewed: {karten}\n\nThe dashboards are backed up first. If something fails, "
                    "the previous state is restored. Automations and helpers that are no longer needed are deleted last."),
    "data": {"bestaetigt": "Yes, change now"}}

# Switch “Back to the previous step” on every page that can show it
ZURUECK_TEXT = "↩ Back to the previous step"
ZURUECK_HILFE = "Switch on and click OK: the previous page appears again with your entries. Entries made on this page are not kept."
for bereich in ("config", "options"):
    for schritt in ("funktionen", "profil", "fenster", "fenster_extern", "werte", "termin", "klima_sender", "klima", "klima_geraet", "klima_schalter", "pv", "altsteuerung", "alte_karten",
                    "dashboard", "ansicht", "platz", "position", "bestaetigen", "lernen_auswahl", "aendern_bestaetigen"):
        st = TEXTE[bereich]["step"].get(schritt)
        if st is None:
            continue
        st = TEXTE[bereich]["step"][schritt] = json.loads(json.dumps(st))  # no shared objects between config and options
        st.setdefault("data", {})["zurueck"] = ZURUECK_TEXT
        st.setdefault("data_description", {})["zurueck"] = ZURUECK_HILFE
