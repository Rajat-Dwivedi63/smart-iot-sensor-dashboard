# 📡 Smart IoT Sensor Dashboard

A real-time sensor data collection and visualisation system using **Arduino**, **Python**, **MySQL**, and a modern **HTML/CSS** web frontend.

## 🔥 Features
- **Arduino** reads Temperature (DHT11), Humidity, and Light (LDR) sensors
- **Python** backend reads serial data and stores readings in MySQL every 2 seconds
- **Flask REST API** serves live and historical data
- **Interactive Dashboard** with live Chart.js charts, metric cards, and a data table

## 🏗️ Architecture
```
[Arduino + Sensors]
       │  (USB/Serial JSON stream)
       ▼
[Python Serial Reader] ──► [MySQL Database]
       │
       ▼
[Flask REST API]  ──►  [HTML/CSS Dashboard]
```

## 📁 Project Structure
```
smart-iot-sensor-dashboard/
├── arduino/
│   └── sensor_sketch.ino      # Arduino code
├── database/
│   └── schema.sql             # MySQL table definitions
├── frontend/
│   └── index.html             # Live dashboard (Chart.js)
└── python/
    ├── app.py                 # Flask API + serial reader
    └── requirements.txt
```

## ⚙️ Setup Instructions

### 1. MySQL
```sql
mysql -u root -p < database/schema.sql
```

### 2. Python Backend
```bash
cd python
pip install -r requirements.txt
# Edit DB_CONFIG in app.py with your MySQL credentials
python app.py --port COM3        # Windows
python app.py --port /dev/ttyUSB0  # Linux/Mac
python app.py --no-serial          # API + DB only (no Arduino)
```

### 3. Arduino
- Install the **DHT sensor library** via Arduino Library Manager
- Connect DHT11 to Pin 2, LDR to A0
- Upload `arduino/sensor_sketch.ino`

### 4. Frontend
Open `frontend/index.html` in any browser.  
The dashboard auto-polls `http://localhost:5000/api` every 3 seconds.

## 🌐 API Endpoints
| Endpoint | Description |
|---|---|
| `GET /api/latest` | Most recent sensor reading |
| `GET /api/history?limit=50` | Last N readings |
| `GET /api/stats` | 24-hour min/max/avg stats |

## 🛠️ Technologies
- **Arduino** (C++) — sensor data acquisition
- **Python** — pyserial, Flask, mysql-connector-python
- **MySQL** — timestamped relational storage
- **HTML5 / CSS3 / JavaScript** — Chart.js frontend

## 📄 License
MIT
