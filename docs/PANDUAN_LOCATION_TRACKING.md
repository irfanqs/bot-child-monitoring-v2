# 📍 Panduan Location Tracking - Notifikasi Jemput Anak

## Deskripsi
Fitur location tracking memungkinkan orang tua untuk mengirim notifikasi otomatis ke device IoT anak ketika mereka sudah dekat dengan sekolah (dalam radius 200 meter).

## Cara Kerja

### Flow Sistem
1. **Orang tua** memulai tracking dengan `/track_jemput`
2. **Orang tua** share live location via Telegram
3. **Sistem** menghitung jarak antara lokasi orang tua dengan sekolah
4. Ketika jarak ≤ 200 meter:
   - **Sistem** kirim POST ke Antares dengan format:
     ```json
     {
       "posisi_ortu_dekat": "ya",
       "device_id": "nino_001"
     }
     ```
5. **Device ESP32** menerima notifikasi dan memberitahu anak
6. **Guru/Orang Tua** menerima konfirmasi via Telegram

---

## Command untuk Orang Tua

### 1. `/track_jemput`
Memulai location tracking untuk proses jemput anak.

**Syarat:**
- Sudah terdaftar sebagai orang tua
- Sudah memiliki anak terdaftar
- Anak sudah memiliki device IoT

**Langkah:**
```
1. Ketik: /track_jemput
2. Bot akan memberikan instruksi untuk share live location
3. Klik ikon 📎 (attachment) di Telegram
4. Pilih "Location"
5. Pilih "Share Live Location"
6. Pilih durasi (minimal 15 menit)
7. Mulai perjalanan ke sekolah
```

**Output:**
```
📍 Tracking Lokasi Aktif

Anak: Nino Ahmad
Device: ESP32 Nino 001

Silakan share lokasi Anda secara real-time:
1. Klik ikon 📎 (attachment)
2. Pilih 'Location'
3. Pilih 'Share Live Location'
4. Pilih durasi (15 menit atau lebih)

Ketika Anda dalam radius 200m dari sekolah, 
sistem akan mengirim notifikasi ke device anak.

Gunakan /stop_tracking untuk berhenti.
```

### 2. `/stop_tracking`
Menghentikan location tracking.

**Langkah:**
```
Ketik: /stop_tracking
```

**Output:**
```
🛑 Tracking lokasi dihentikan

Terima kasih telah menggunakan layanan tracking.
```

---

## Update Real-time

### Update Jarak
Setiap kali lokasi orang tua berubah, bot akan mengirim update jarak:
```
📍 Jarak ke sekolah: 350 meter
Target: 200 meter
```

### Notifikasi Sudah Dekat
Ketika jarak ≤ 200m:
```
✅ Orang tua sudah dekat!

Notifikasi telah dikirim ke device Nino Ahmad.
Jarak Anda: 180 meter dari sekolah.

Tracking akan tetap aktif. Gunakan /stop_tracking untuk berhenti.
```

### Notifikasi Menjauh
Jika orang tua menjauh lagi (> 300m setelah notifikasi):
```
📍 Anda telah menjauh dari sekolah.
Notifikasi akan dikirim lagi jika Anda kembali dalam radius 200m.
```

---

## Konfigurasi di `.env`

Tambahkan koordinat sekolah dan radius di file `.env`:

```env
# School Location Configuration
SCHOOL_LATITUDE=-7.2575      # Latitude sekolah
SCHOOL_LONGITUDE=110.4125    # Longitude sekolah
PROXIMITY_RADIUS_KM=0.2      # Radius dalam km (0.2 = 200 meter)
```

### Cara Mendapatkan Koordinat Sekolah

**Metode 1: Google Maps**
1. Buka Google Maps
2. Cari lokasi sekolah
3. Klik kanan pada pin lokasi
4. Pilih koordinat (akan otomatis dicopy)
5. Format: `-7.2575, 110.4125`

**Metode 2: Telegram**
1. Buka Telegram
2. Share lokasi sekolah
3. Copy koordinat dari URL

**Metode 3: GPS Logger**
1. Install aplikasi GPS Logger
2. Kunjungi sekolah
3. Catat koordinat

---

## Format POST ke Antares

### Endpoint
```
POST https://platform.antares.id:8443/~/antares-cse/antares-id/{APP_NAME}/{DEVICE_ID}
```

### Headers
```
X-M2M-Origin: {ACCESS_KEY}
Content-Type: application/json;ty=4
Accept: application/json
```

### Payload
```json
{
  "m2m:cin": {
    "xmlns:m2m": "http://www.onem2m.org/xml/protocols",
    "cnf": "application/json",
    "con": "{\"posisi_ortu_dekat\":\"ya\", \"device_id\":\"nino_001\"}"
  }
}
```

### Implementasi Python
```python
# File: antares_api.py

def send_parent_nearby(self, device_id):
    """
    Kirim notifikasi ke device bahwa orang tua sudah dekat
    """
    data = {
        "posisi_ortu_dekat": "ya",
        "device_id": device_id
    }
    return self.send_data(device_id, data)

def send_data(self, device_id, data):
    """
    Kirim data ke device dengan format Antares
    """
    url = f"{self.base_url}/{self.app_name}/{device_id}"
    
    payload = {
        "m2m:cin": {
            "xmlns:m2m": "http://www.onem2m.org/xml/protocols",
            "cnf": "application/json",
            "con": json.dumps(data)
        }
    }
    
    response = requests.post(
        url, 
        json=payload, 
        headers=self.headers, 
        timeout=10
    )
    
    return response.status_code in [200, 201]
```

---

## GET Method - Cek Status Jatuh

### Fungsi
Mengecek apakah device mendeteksi kejadian jatuh.

### Implementasi
```python
# File: antares_api.py

def get_fall_status(self, device_id):
    """
    Cek status jatuh dari device (GET method)
    
    Returns: 
        {
            "fall_detected": True/False,
            "device_id": "nino_001",
            "timestamp": "2024-01-15 10:30:00",
            "location": "Ruang Kelas 1A",
            "severity": "high",
            "raw_data": {...}
        }
    """
    latest_data = self.get_latest_data(device_id)
    
    if not latest_data:
        return {
            "fall_detected": False,
            "message": "Tidak ada data dari device"
        }
    
    # Cek indikasi jatuh dari sensor
    fall_detected = False
    
    if 'fall' in latest_data and latest_data['fall'] == 'yes':
        fall_detected = True
    elif 'jatuh' in latest_data and latest_data['jatuh'] == 'ya':
        fall_detected = True
    elif 'fall_detected' in latest_data and latest_data['fall_detected']:
        fall_detected = True
    
    result = {
        "fall_detected": fall_detected,
        "device_id": device_id,
        "timestamp": latest_data.get('timestamp', 'N/A'),
        "raw_data": latest_data
    }
    
    if fall_detected:
        result['location'] = latest_data.get('location', 'Unknown')
        result['severity'] = latest_data.get('severity', 'medium')
    
    return result
```

### Penggunaan
```python
# Cek status jatuh untuk device tertentu
status = antares_api.get_fall_status("nino_001")

if status['fall_detected']:
    print(f"⚠️ JATUH TERDETEKSI!")
    print(f"Device: {status['device_id']}")
    print(f"Waktu: {status['timestamp']}")
    print(f"Lokasi: {status['location']}")
    print(f"Severity: {status['severity']}")
else:
    print("✅ Tidak ada kejadian jatuh")
```

---

## Algoritma Perhitungan Jarak

Menggunakan **Haversine Formula** untuk menghitung jarak antara 2 koordinat GPS:

```python
from math import radians, sin, cos, sqrt, atan2

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Hitung jarak antara 2 koordinat GPS
    
    Args:
        lat1, lon1: Koordinat lokasi 1
        lat2, lon2: Koordinat lokasi 2
    
    Returns:
        Jarak dalam kilometer
    """
    # Radius bumi dalam km
    R = 6371.0
    
    # Konversi ke radian
    lat1, lon1 = radians(lat1), radians(lon1)
    lat2, lon2 = radians(lat2), radians(lon2)
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    distance_km = R * c
    return distance_km
```

---

## Testing

### Test 1: Tracking Normal
```bash
# 1. Start tracking
/track_jemput

# 2. Share live location
# (Di Telegram: attachment → location → share live location)

# 3. Lihat update jarak real-time
📍 Jarak ke sekolah: 450 meter
Target: 200 meter

# 4. Ketika mendekati sekolah (≤200m)
✅ Orang tua sudah dekat!
Notifikasi telah dikirim ke device Nino Ahmad.
```

### Test 2: Stop Tracking
```bash
# Stop tracking sebelum sampai sekolah
/stop_tracking

🛑 Tracking lokasi dihentikan
```

### Test 3: Cek Fall Status
```python
# Di Python console atau script
from antares_api import antares_api

status = antares_api.get_fall_status("nino_001")
print(status)
```

---

## Troubleshooting

### 1. Notifikasi tidak terkirim
**Penyebab:**
- Koordinat sekolah salah
- ANTARES_ACCESS_KEY tidak valid
- Device ID tidak terdaftar

**Solusi:**
```bash
# 1. Cek konfigurasi
python -c "from config import *; print(f'School: {SCHOOL_LATITUDE}, {SCHOOL_LONGITUDE}')"

# 2. Test koneksi Antares
python -c "from antares_api import antares_api; print(antares_api.validate_device('nino_001'))"

# 3. Cek mapping device
python setup_relasi.py show
```

### 2. Jarak tidak dihitung
**Penyebab:**
- Live location tidak aktif
- Permission GPS ditolak

**Solusi:**
- Pastikan "Share Live Location" bukan "Send Current Location"
- Enable GPS di smartphone
- Beri permission location ke Telegram

### 3. Spam notifikasi
**Penyebab:**
- Flag `notified` tidak berfungsi
- Orang tua bergerak di sekitar radius 200m

**Solusi:**
- Sistem sudah menggunakan flag untuk mencegah spam
- Notifikasi hanya dikirim sekali
- Reset jika jarak > 300m

---

## Integrasi dengan ESP32

### Code Arduino (ESP32)
```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

void checkAntaresData() {
  HTTPClient http;
  String url = "https://platform.antares.id:8443/~/antares-cse/antares-id/" 
               + String(APP_NAME) + "/" + String(DEVICE_ID) + "/la";
  
  http.begin(url);
  http.addHeader("X-M2M-Origin", ACCESS_KEY);
  http.addHeader("Accept", "application/json");
  
  int httpCode = http.GET();
  
  if (httpCode == 200) {
    String payload = http.getString();
    
    DynamicJsonDocument doc(1024);
    deserializeJson(doc, payload);
    
    String con = doc["m2m:cin"]["con"];
    
    DynamicJsonDocument dataDoc(512);
    deserializeJson(dataDoc, con);
    
    // Cek notifikasi jemput
    if (dataDoc["posisi_ortu_dekat"] == "ya") {
      Serial.println("🔔 ORANG TUA SUDAH DEKAT!");
      
      // Aktifkan buzzer/LED/notifikasi
      digitalWrite(BUZZER_PIN, HIGH);
      delay(2000);
      digitalWrite(BUZZER_PIN, LOW);
      
      // Tampilkan di OLED
      display.clearDisplay();
      display.setCursor(0, 0);
      display.println("ORANG TUA");
      display.println("SUDAH DEKAT");
      display.display();
    }
  }
  
  http.end();
}

void loop() {
  // Check setiap 5 detik
  checkAntaresData();
  delay(5000);
}
```

---

## Roadmap Pengembangan

### Phase 1 (Current) ✅
- [x] Location tracking real-time
- [x] Notifikasi otomatis radius 200m
- [x] POST ke Antares dengan format benar
- [x] GET untuk cek fall status

### Phase 2 (Next)
- [ ] Notifikasi ke guru ketika orang tua jemput
- [ ] History tracking perjalanan
- [ ] Estimasi waktu tiba (ETA)
- [ ] Multiple pickup locations
- [ ] Geofencing untuk area aman

### Phase 3 (Future)
- [ ] Notifikasi push untuk ESP32
- [ ] Dashboard web untuk monitoring
- [ ] Analytics jarak dan waktu jemput
- [ ] Integration dengan Google Maps API
- [ ] Offline mode support

---

## Support

Jika ada pertanyaan atau issue:
1. Cek dokumentasi ini terlebih dahulu
2. Test dengan `/track_jemput` dan lihat error message
3. Cek log di terminal bot
4. Hubungi admin sistem

---

**Dibuat:** 2024
**Update Terakhir:** 2024
**Versi:** 1.0
