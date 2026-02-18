#!/bin/bash

# Run a single terminal
echo "Running system command..."
date

# -------- CONFIG --------
RETRY_DELAY=5

# List of WiFi networks (format: SSID:password)
WIFI_LIST=(
  "carbantis:carbantis"
  "sudoyantra:sudoyantra"
  "iPhone:carbantis"
)

# Go to project folder and activate Python environment
cd ~/Desktop/Sensor-Edge-Server || exit 1
source env/bin/activate

# ---------------- FUNCTIONS ----------------

check_internet() {
  ping -c 1 -W 2 8.8.8.8 >/dev/null 2>&1
}

connect_wifi() {
  echo "Reconnecting WiFi..."
  for wifi in "${WIFI_LIST[@]}"; do
    SSID="${wifi%%:*}"
    PASS="${wifi##*:}"

    echo "Trying WiFi: $SSID"
    nmcli dev wifi connect "$SSID" password "$PASS" >/dev/null 2>&1

    if [ $? -eq 0 ]; then
      echo "Connected to $SSID"
      sleep 3
      return 0
    fi
  done

  echo "All WiFi attempts failed"
  return 1
}

# ---------------- MAIN LOOP ----------------

while true; do
  echo "Checking internet..."

  if ! check_internet; then
    echo "No internet. Reconnecting WiFi..."
    if ! connect_wifi; then
      echo "Retrying WiFi in $RETRY_DELAY seconds..."
      sleep $RETRY_DELAY
      continue
    fi
    sleep 3
  fi

  echo "Internet OK. Running Python script..."
  python3 all_sensor.py

  if [ $? -eq 0 ]; then
    echo "Python script finished successfully"
    exit 0
  else
    echo "Python error. Retrying in $RETRY_DELAY seconds..."
    sleep $RETRY_DELAY
  fi
done
