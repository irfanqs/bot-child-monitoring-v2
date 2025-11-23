# 📡 Format POST dari Device ke Webhook

## Format Data

### 1. Format Sederhana (Direct)
```json
{
  "kondisi": "terjatuh",
  "device_id": "nino_005"
}
```

### 2. Format dengan Detail Lokasi
```json
{
  "kondisi": "terjatuh",
  "device_id": "nino_005",
  "lokasi": "Ruang Kelas 1A",
  "tingkat": "high"
}
```

### 3. Status Normal
```json
{
  "kondisi": "normal",
  "device_id": "nino_005"
}
```

---

## Field yang Didukung

| Field | Type | Required | Deskripsi | Contoh |
|-------|------|----------|-----------|--------|
| `kondisi` | string | ✅ Yes | Status device | `"terjatuh"`, `"normal"` |
| `device_id` | string | ✅ Yes | ID device ESP32 | `"nino_001"` |
| `lokasi` | string | ❌ No | Lokasi kejadian | `"Ruang Kelas 1A"` |
| `tingkat` | string | ❌ No | Tingkat severity | `"low"`, `"medium"`, `"high"` |

---

## Kondisi yang Didukung

### Kondisi Jatuh
Salah satu dari:
- `"terjatuh"`
- `"fall"`
- `"jatuh"`

**Aksi:**
- ✅ Simpan ke database (tabel `fall_events`)
- ✅ Kirim notifikasi ke orang tua
- ✅ Kirim notifikasi ke guru
- ✅ Return status success

### Kondisi Normal
Salah satu dari:
- `"normal"`
- `"ok"`
- `"aman"`

**Aksi:**
- ✅ Update last_ping device
- ✅ Return status success
- ❌ Tidak kirim notifikasi

---

## Endpoint Webhook

### URL
```
POST http://YOUR_SERVER:5000/webhook/antares
```

### Headers
```
Content-Type: application/json
```

### Request Body
```json
{
  "kondisi": "terjatuh",
  "device_id": "nino_001"
}
```

### Response Success (200)
```json
{
  "status": "success",
  "message": "Fall event processed and notifications sent",
  "device_id": "nino_001",
  "child": "Nino Ahmad",
  "event": "fall"
}
```

### Response Warning (200)
```json
{
  "status": "warning",
  "message": "Device not found in database"
}
```

### Response Error (400/500)
```json
{
  "status": "error",
  "message": "Error description"
}
```

---

## Code ESP32 (Arduino)

### Setup WiFi & Antares
```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi Configuration
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Antares Configuration
const char* ANTARES_URL = "https://platform.antares.id:8443/~/antares-cse/antares-id";
const char* APP_NAME = "your_app_name";
const char* DEVICE_ID = "nino_001";
const char* ACCESS_KEY = "your_access_key";

void setup() {
  Serial.begin(115200);
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }
  Serial.println("Connected to WiFi");
}
```

### Kirim Data Jatuh ke Antares
```cpp
void sendFallEvent() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    // URL Antares
    String url = String(ANTARES_URL) + "/" + APP_NAME + "/" + DEVICE_ID;
    
    // Prepare JSON data
    StaticJsonDocument<256> doc;
    doc["kondisi"] = "terjatuh";
    doc["device_id"] = DEVICE_ID;
    doc["lokasi"] = "Ruang Kelas 1A";
    doc["tingkat"] = "high";
    
    // Serialize to string
    String jsonData;
    serializeJson(doc, jsonData);
    
    // Prepare Antares format
    StaticJsonDocument<512> antares;
    antares["m2m:cin"]["xmlns:m2m"] = "http://www.onem2m.org/xml/protocols";
    antares["m2m:cin"]["cnf"] = "application/json";
    antares["m2m:cin"]["con"] = jsonData;
    
    String antaresData;
    serializeJson(antares, antaresData);
    
    // Send POST request
    http.begin(url);
    http.addHeader("Content-Type", "application/json;ty=4");
    http.addHeader("X-M2M-Origin", ACCESS_KEY);
    http.addHeader("Accept", "application/json");
    
    int httpCode = http.POST(antaresData);
    
    if (httpCode == 200 || httpCode == 201) {
      Serial.println("✅ Data sent successfully");
      String response = http.getString();
      Serial.println(response);
    } else {
      Serial.print("❌ Error: ");
      Serial.println(httpCode);
    }
    
    http.end();
  } else {
    Serial.println("❌ WiFi not connected");
  }
}
```

### Deteksi Jatuh dengan MPU6050
```cpp
#include <MPU6050.h>

MPU6050 mpu;

// Threshold untuk deteksi jatuh
const float FALL_THRESHOLD = 2.5;  // G-force
bool fallDetected = false;

void setup() {
  // ... WiFi setup ...
  
  // Initialize MPU6050
  Wire.begin();
  mpu.initialize();
  
  if (mpu.testConnection()) {
    Serial.println("MPU6050 connected");
  } else {
    Serial.println("MPU6050 connection failed");
  }
}

void loop() {
  // Read accelerometer
  int16_t ax, ay, az;
  mpu.getAcceleration(&ax, &ay, &az);
  
  // Convert to G-force
  float accelX = ax / 16384.0;
  float accelY = ay / 16384.0;
  float accelZ = az / 16384.0;
  
  // Calculate total acceleration
  float totalAccel = sqrt(accelX*accelX + accelY*accelY + accelZ*accelZ);
  
  // Detect fall (sudden change in acceleration)
  if (totalAccel > FALL_THRESHOLD && !fallDetected) {
    Serial.println("🚨 FALL DETECTED!");
    fallDetected = true;
    
    // Send to Antares
    sendFallEvent();
    
    // Debounce
    delay(5000);
    fallDetected = false;
  }
  
  delay(100);
}
```

### Send Status Normal (Heartbeat)
```cpp
void sendHeartbeat() {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    
    String url = String(ANTARES_URL) + "/" + APP_NAME + "/" + DEVICE_ID;
    
    // Prepare JSON
    StaticJsonDocument<128> doc;
    doc["kondisi"] = "normal";
    doc["device_id"] = DEVICE_ID;
    
    String jsonData;
    serializeJson(doc, jsonData);
    
    // Antares format
    StaticJsonDocument<256> antares;
    antares["m2m:cin"]["xmlns:m2m"] = "http://www.onem2m.org/xml/protocols";
    antares["m2m:cin"]["cnf"] = "application/json";
    antares["m2m:cin"]["con"] = jsonData;
    
    String antaresData;
    serializeJson(antares, antaresData);
    
    http.begin(url);
    http.addHeader("Content-Type", "application/json;ty=4");
    http.addHeader("X-M2M-Origin", ACCESS_KEY);
    
    int httpCode = http.POST(antaresData);
    
    if (httpCode == 200 || httpCode == 201) {
      Serial.println("💓 Heartbeat sent");
    }
    
    http.end();
  }
}

void loop() {
  // ... fall detection ...
  
  // Send heartbeat every 30 seconds
  static unsigned long lastHeartbeat = 0;
  if (millis() - lastHeartbeat > 30000) {
    sendHeartbeat();
    lastHeartbeat = millis();
  }
}
```

---

## Testing

### 1. Manual Test dengan curl
```bash
# Test fall event
curl -X POST http://localhost:5000/webhook/antares \
  -H "Content-Type: application/json" \
  -d '{"kondisi": "terjatuh", "device_id": "nino_001"}'

# Test normal status
curl -X POST http://localhost:5000/webhook/antares \
  -H "Content-Type: application/json" \
  -d '{"kondisi": "normal", "device_id": "nino_001"}'

# Test with location
curl -X POST http://localhost:5000/webhook/antares \
  -H "Content-Type: application/json" \
  -d '{"kondisi": "terjatuh", "device_id": "nino_001", "lokasi": "Ruang Kelas 1A", "tingkat": "high"}'
```

### 2. Test dengan Python Script
```bash
python test_webhook.py
```

### 3. Test dengan Postman
1. Buat POST request ke `http://localhost:5000/webhook/antares`
2. Set Header: `Content-Type: application/json`
3. Body (raw JSON):
   ```json
   {
     "kondisi": "terjatuh",
     "device_id": "nino_001"
   }
   ```
4. Send request
5. Lihat response

---

## Troubleshooting

### Device ID tidak ditemukan
**Error:**
```json
{
  "status": "warning",
  "message": "Device not found in database"
}
```

**Solution:**
```bash
# Cek device di database
python -c "
from database import get_session, IoTDevice
session = get_session()
devices = session.query(IoTDevice).all()
for d in devices:
    print(f'{d.device_id} - {d.device_name}')
"

# Atau gunakan setup_relasi.py
python setup_relasi.py show
```

### Device belum linked ke murid
**Error:**
```json
{
  "status": "warning",
  "message": "Device not linked to any child"
}
```

**Solution:**
```bash
# Link device ke child
python setup_relasi.py

# Pilih option 4: Hubungkan Device ke Murid
```

### Notifikasi tidak terkirim
**Penyebab:**
- Parent/Teacher tidak punya telegram_id
- Telegram bot tidak berjalan

**Solution:**
```bash
# 1. Cek telegram_id
python -c "
from database import get_session, Parent, Teacher
session = get_session()
parents = session.query(Parent).all()
for p in parents:
    print(f'{p.name}: {p.telegram_id}')
"

# 2. Pastikan bot berjalan
# Terminal 1: Bot
python bot.py

# Terminal 2: Webhook
python webhook_server.py
```

---

## Monitoring

### Log Webhook Server
```
📡 WEBHOOK RECEIVED FROM ANTARES
============================================================
Raw Data: {
  "kondisi": "terjatuh",
  "device_id": "nino_001"
}
📱 Format: Direct from device
📱 Device ID: nino_001
📦 Content: {'kondisi': 'terjatuh', 'device_id': 'nino_001'}
👶 Murid: Nino Ahmad
🚨 FALL EVENT DETECTED!
📤 Mengirim notifikasi ke orang tua: Siti Nurhaliza
📤 Mengirim notifikasi ke guru: Ibu Ani
✅ Notifikasi terkirim!
```

### Log Database
```python
# Cek fall events
from database import get_session, FallEvent, Child

session = get_session()
events = session.query(FallEvent).join(Child).all()

for event in events:
    print(f"Child: {event.child.name}")
    print(f"Time: {event.timestamp}")
    print(f"Location: {event.location}")
    print(f"Severity: {event.severity}")
    print(f"Notified: {event.notified}")
    print("-" * 40)
```

---

**Update:** 2024  
**Version:** 1.0  
**Status:** ✅ Ready for Production
