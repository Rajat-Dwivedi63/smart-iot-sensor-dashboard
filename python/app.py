"""
Smart IoT Sensor Dashboard - Python Backend
Reads serial data from Arduino, stores in MySQL, and serves a REST API
for the HTML frontend.

Requirements:
    pip install pyserial mysql-connector-python flask flask-cors

Usage:
    python app.py --port COM3 --baud 9600
"""

import serial
import json
import time
import threading
import argparse
from datetime import datetime

import mysql.connector
from flask import Flask, jsonify, request
from flask_cors import CORS

# ─── Configuration ─────────────────────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "your_password",   # <-- change this
    "database": "iot_dashboard",
}

DEVICE_ID   = 1          # Must match devices.id in MySQL
SERIAL_PORT = "COM3"     # e.g. /dev/ttyUSB0 on Linux/Mac
BAUD_RATE   = 9600
READ_TIMEOUT = 5         # seconds

# ─── Flask App ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

# ─── Database Helpers ──────────────────────────────────────────────────────────
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def insert_reading(temperature: float, humidity: float, light: int):
    """Insert one sensor reading into MySQL."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sensor_readings (device_id, temperature, humidity, light) "
        "VALUES (%s, %s, %s, %s)",
        (DEVICE_ID, temperature, humidity, light),
    )
    conn.commit()
    cursor.close()
    conn.close()


# ─── Serial Reader Thread ──────────────────────────────────────────────────────
def serial_reader(port: str, baud: int):
    """Background thread: reads JSON lines from Arduino and saves to DB."""
    print(f"[Serial] Opening {port} @ {baud} baud …")
    try:
        ser = serial.Serial(port, baud, timeout=READ_TIMEOUT)
        time.sleep(2)  # wait for Arduino reset
        print("[Serial] Connected. Listening for data …")
        while True:
            raw = ser.readline().decode("utf-8", errors="ignore").strip()
            if not raw or raw.startswith("Arduino"):
                continue
            try:
                data = json.loads(raw)
                if "error" in data:
                    print(f"[Arduino Error] {data['error']}")
                    continue
                insert_reading(
                    data["temperature"],
                    data["humidity"],
                    data["light"],
                )
                print(
                    f"[{datetime.now().strftime('%H:%M:%S')}] "
                    f"Temp={data['temperature']}°C  "
                    f"Hum={data['humidity']}%  "
                    f"Light={data['light']}"
                )
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[Parse Error] {e} — raw: {raw}")
    except serial.SerialException as e:
        print(f"[Serial Error] {e}")
        print("[Serial] Running in API-only mode (no live Arduino data).")


# ─── REST API Endpoints ────────────────────────────────────────────────────────
@app.route("/api/latest", methods=["GET"])
def get_latest():
    """Return the most recent sensor reading."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM sensor_readings WHERE device_id=%s "
        "ORDER BY recorded_at DESC LIMIT 1",
        (DEVICE_ID,),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if row:
        row["recorded_at"] = str(row["recorded_at"])
    return jsonify(row or {})


@app.route("/api/history", methods=["GET"])
def get_history():
    """Return the last N readings (default 50)."""
    limit = min(int(request.args.get("limit", 50)), 500)
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM sensor_readings WHERE device_id=%s "
        "ORDER BY recorded_at DESC LIMIT %s",
        (DEVICE_ID, limit),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    for r in rows:
        r["recorded_at"] = str(r["recorded_at"])
    return jsonify(list(reversed(rows)))


@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Return min/max/avg for the last 24 h."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT
            ROUND(MIN(temperature),1) AS temp_min,
            ROUND(MAX(temperature),1) AS temp_max,
            ROUND(AVG(temperature),1) AS temp_avg,
            ROUND(MIN(humidity),1) AS hum_min,
            ROUND(MAX(humidity),1) AS hum_max,
            ROUND(AVG(humidity),1) AS hum_avg,
            ROUND(MIN(light),0) AS light_min,
            ROUND(MAX(light),0) AS light_max,
            ROUND(AVG(light),0) AS light_avg
        FROM sensor_readings
        WHERE device_id=%s
          AND recorded_at >= NOW() - INTERVAL 24 HOUR
        """,
        (DEVICE_ID,),
    )
    stats = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify(stats or {})


# ─── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IoT Sensor Dashboard Backend")
    parser.add_argument("--port",  default=SERIAL_PORT, help="Serial port")
    parser.add_argument("--baud",  default=BAUD_RATE, type=int, help="Baud rate")
    parser.add_argument("--no-serial", action="store_true",
                        help="Disable serial reading (API + DB only)")
    args = parser.parse_args()

    if not args.no_serial:
        t = threading.Thread(target=serial_reader, args=(args.port, args.baud), daemon=True)
        t.start()
    else:
        print("[Info] Running without serial connection.")

    print("[Flask] Starting API server on http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
