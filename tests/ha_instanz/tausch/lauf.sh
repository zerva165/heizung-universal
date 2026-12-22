#!/bin/zsh
# Gerätetausch gegen das ECHTE Better Thermostat 2.0.1 in einer eigenen lokalen Test-Instanz, Port 8125 – kann neben lauf.sh laufen.
# Aufruf: lauf.sh <HA-venv> <Arbeitsordner> <Ordner custom_components/better_thermostat aus Better Thermostat 2.0.1>
# (Better Thermostat ist nicht Teil dieses Repositorys: https://github.com/KartoffelToby/better_thermostat/releases/tag/2.0.1)
set -e
HIER="${0:A:h}"; VENV="$1"; ARBEIT="$2"; BT="$3"
[[ -n "$VENV" && -n "$ARBEIT" && -f "$BT/manifest.json" ]] || { echo "Aufruf: lauf.sh <venv mit homeassistant> <Arbeitsordner> <Ordner von Better Thermostat 2.0.1>"; exit 2; }
pkill -f "hass -c $ARBEIT" 2>/dev/null || true
for i in $(seq 1 30); do pgrep -f "hass -c $ARBEIT" > /dev/null || break; python3 -c "import time; time.sleep(1)"; done
rm -rf "$ARBEIT"; mkdir -p "$ARBEIT/.storage"
cp -R "$HIER/../vorlage/." "$ARBEIT/"
sed -i '' 's/server_port: 8124/server_port: 8125/' "$ARBEIT/configuration.yaml"
rm -rf "$ARBEIT/custom_components/better_thermostat"
cp -R "$BT" "$ARBEIT/custom_components/better_thermostat"
# Wahlweise Abhängigkeiten (Z-Wave, Recorder) nicht nachinstallieren – der Programmcode bleibt das Original
python3 -c "import json,sys; p=sys.argv[1]; m=json.load(open(p)); m['after_dependencies']=['climate']; json.dump(m,open(p,'w'))" "$ARBEIT/custom_components/better_thermostat/manifest.json"
for d in hz_funk_a hz_funk_b; do
  cp -R "$HIER/funk" "$ARBEIT/custom_components/$d"
  echo "{\"domain\":\"$d\",\"name\":\"$d\",\"codeowners\":[],\"config_flow\":true,\"documentation\":\"https://example.invalid\",\"iot_class\":\"local_push\",\"requirements\":[],\"version\":\"1.0.0\"}" > "$ARBEIT/custom_components/$d/manifest.json"
done
cp -R "$HIER/../../../custom_components/heizung_universal" "$ARBEIT/custom_components/"
echo '{"version":4,"minor_version":1,"key":"onboarding","data":{"done":["user","core_config","analytics","integration"]}}' > "$ARBEIT/.storage/onboarding"
"$VENV/bin/hass" --script auth -c "$ARBEIT" add test hz-test-instanz > /dev/null
nohup "$VENV/bin/hass" -c "$ARBEIT" > "$ARBEIT/hass.log" 2>&1 &
PID=$!
for i in $(seq 1 90); do
  [[ "$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8125/manifest.json)" == "200" ]] && break
  python3 -c "import time; time.sleep(1)"
done
python3 -c "import time; time.sleep(5)"
set +e
python3 -I "$HIER/abnahme_tausch.py" "$ARBEIT"; R=$?
kill $PID 2>/dev/null
exit $R
