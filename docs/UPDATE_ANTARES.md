# 🎯 RINGKASAN UPDATE: Integrasi Antares dengan Format POST/GET

## ✅ Yang Sudah Diupdate

### 1. File `antares_api.py`
**Update yang dilakukan:**
- ✅ Method `send_data()` sekarang menggunakan format POST yang benar sesuai Antares:
  ```python
  payload = {
      "m2m:cin": {
          "xmlns:m2m": "http://www.onem2m.org/xml/protocols",
          "cnf": "application/json",
          "con": json.dumps(data)
      }
  }
  ```

- ✅ Ditambahkan method `send_parent_nearby(device_id)`:
  - Kirim notifikasi "posisi_ortu_dekat: ya" ke ESP32
  - Dipanggil otomatis saat parent dalam radius 200m

- ✅ Ditambahkan method `get_fall_status(device_id)`:
  - GET method untuk cek status jatuh dari device
  - Return: fall_detected, timestamp, location, severity
  - Support multiple format data: 'fall', 'jatuh', 'fall_detected'

**Contoh penggunaan:**
```python
from antares_api import antares_api

# POST: Kirim notifikasi jemput
antares_api.send_parent_nearby("nino_001")

# GET: Cek status jatuh
status = antares_api.get_fall_status("nino_001")
if status['fall_detected']:
    print(f"⚠️ Jatuh terdeteksi! Lokasi: {status['location']}")
```

---

### 2. File `handlers/parent.py`
**Handler baru yang ditambahkan:**

#### a. `start_location_sharing()` - Command: `/track_jemput`
- Memulai tracking lokasi orang tua
- Validasi: parent terdaftar, punya anak, anak punya device
- Set flag `tracking_active = True`
- Instruksi cara share live location

#### b. `stop_location_sharing()` - Command: `/stop_tracking`
- Menghentikan tracking lokasi
- Set flag `tracking_active = False`

#### c. `handle_location_update()` - Handler otomatis
- Menerima update lokasi real-time dari Telegram
- Hitung jarak menggunakan **Haversine Formula**
- Update jarak setiap perubahan lokasi
- Jika ≤ 200m:
  - Kirim POST ke Antares: `send_parent_nearby(device_id)`
  - Set flag `notified = True` (prevent spam)
  - Konfirmasi ke parent
- Jika > 300m setelah notifikasi:
  - Reset flag `notified = False`
  - Allow notifikasi lagi jika kembali dekat

**Flow:**
```
Parent /track_jemput
  ↓
Share Live Location
  ↓
Bot hitung jarak setiap update
  ↓
Jarak ≤ 200m?
  ↓ Yes
POST ke Antares → ESP32 → Notifikasi Anak
  ↓
Parent dapat konfirmasi
```

---

### 3. File `bot.py`
**Update:**
- ✅ Import handler baru:
  ```python
  from handlers.parent import (
      ...,
      start_location_sharing, 
      stop_location_sharing, 
      handle_location_update
  )
  ```

- ✅ Tambah handler registration:
  ```python
  application.add_handler(CommandHandler('track_jemput', start_location_sharing))
  application.add_handler(CommandHandler('stop_tracking', stop_location_sharing))
  application.add_handler(MessageHandler(filters.LOCATION, handle_location_update))
  ```

**Command tersedia:**
- `/track_jemput` - Start location tracking
- `/stop_tracking` - Stop location tracking

---

### 4. File `config.py`
**Update:**
```python
# School Location Configuration (untuk tracking jemput)
SCHOOL_LATITUDE = float(os.getenv('SCHOOL_LATITUDE', '-7.491355192520788'))
SCHOOL_LONGITUDE = float(os.getenv('SCHOOL_LONGITUDE', '112.66926480984463'))
PROXIMITY_RADIUS_KM = float(os.getenv('PROXIMITY_RADIUS_KM', '0.2'))  # 200 meter
```

**Environment variables baru:**
- `SCHOOL_LATITUDE` - Koordinat latitude sekolah
- `SCHOOL_LONGITUDE` - Koordinat longitude sekolah
- `PROXIMITY_RADIUS_KM` - Radius notifikasi dalam km (default 0.2 = 200m)

---

### 5. File `.env`
**Update:**
```env
# School Location Configuration (untuk tracking jemput)
SCHOOL_LATITUDE=-7.491355192520788
SCHOOL_LONGITUDE=112.66926480984463
PROXIMITY_RADIUS_KM=0.2           # Radius notifikasi jemput (200 meter)
```

**Cara mendapatkan koordinat sekolah:**
1. Google Maps → Klik kanan pada lokasi → Copy koordinat
2. Format: `latitude, longitude`
3. Contoh: `-7.491355192520788, 112.66926480984463`

---

### 6. Dokumentasi Baru
**File yang ditambahkan:**

#### `PANDUAN_LOCATION_TRACKING.md`
Dokumentasi lengkap berisi:
- Cara kerja location tracking
- Command untuk orang tua
- Update real-time (jarak, notifikasi)
- Konfigurasi koordinat sekolah
- Format POST/GET ke Antares
- Algoritma Haversine
- Testing guide
- Troubleshooting
- Integrasi ESP32
- Roadmap pengembangan

#### `UPDATE_ANTARES.md` (file ini)
Summary update yang dilakukan untuk integrasi Antares.

---

## 🚀 Cara Testing

### 1. Test POST - Notifikasi Jemput

**Setup:**
```bash
# 1. Pastikan koordinat sekolah sudah benar di .env
nano .env
# Edit SCHOOL_LATITUDE dan SCHOOL_LONGITUDE

# 2. Pastikan device sudah terdaftar
python setup_relasi.py show
```

**Testing:**
```bash
# 1. Jalankan bot
python bot.py

# 2. Di Telegram (sebagai orang tua):
/start
# Registrasi sebagai Orang Tua

# 3. Mulai tracking
/track_jemput

# 4. Share Live Location
# Klik 📎 → Location → Share Live Location → 15 minutes

# 5. Lihat update jarak real-time
# Bot akan kirim update seperti:
# 📍 Jarak ke sekolah: 350 meter
# Target: 200 meter

# 6. Ketika jarak ≤ 200m
# ✅ Orang tua sudah dekat!
# Notifikasi telah dikirim ke device Nino Ahmad.
```

**Validasi:**
```bash
# Cek log bot, harus ada:
✓ Data berhasil dikirim ke nino_001: {'posisi_ortu_dekat': 'ya', 'device_id': 'nino_001'}
```

---

### 2. Test GET - Cek Fall Status

**Testing via Python:**
```python
from antares_api import antares_api

# Cek status jatuh untuk device
status = antares_api.get_fall_status("nino_001")

print("Fall Detected:", status['fall_detected'])
print("Device ID:", status['device_id'])
print("Timestamp:", status['timestamp'])

if status['fall_detected']:
    print("Location:", status['location'])
    print("Severity:", status['severity'])
```

**Expected Output (jika tidak ada jatuh):**
```python
{
    'fall_detected': False,
    'device_id': 'nino_001',
    'timestamp': '2024-01-15 10:30:00',
    'raw_data': {...}
}
```

**Expected Output (jika ada jatuh):**
```python
{
    'fall_detected': True,
    'device_id': 'nino_001',
    'timestamp': '2024-01-15 10:30:00',
    'location': 'Ruang Kelas 1A',
    'severity': 'high',
    'raw_data': {...}
}
```

---

### 3. Test Haversine Distance

**Testing perhitungan jarak:**
```python
from math import radians, sin, cos, sqrt, atan2

# Koordinat sekolah
school_lat = -7.491355192520788
school_lon = 112.66926480984463

# Koordinat orang tua (contoh: 150 meter dari sekolah)
parent_lat = -7.490000
parent_lon = 112.669000

# Hitung jarak
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371.0  # Radius bumi dalam km
    
    lat1, lon1 = radians(lat1), radians(lon1)
    lat2, lon2 = radians(lat2), radians(lon2)
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    return R * c

distance_km = calculate_distance(parent_lat, parent_lon, school_lat, school_lon)
distance_m = distance_km * 1000

print(f"Jarak: {distance_m:.0f} meter")
# Output: Jarak: 150 meter (approx)
```

---

## 📋 Checklist Testing

### Pre-Testing
- [ ] `.env` sudah diisi dengan koordinat sekolah yang benar
- [ ] Database sudah di-seed dengan `python seed_data.py seed`
- [ ] Relasi parent-child-device sudah di-setup dengan `python setup_relasi.py`
- [ ] Bot berjalan tanpa error: `python bot.py`

### Testing Location Tracking
- [ ] Command `/track_jemput` berhasil
- [ ] Instruksi share live location muncul
- [ ] Update jarak real-time berfungsi
- [ ] Notifikasi terkirim ketika ≤ 200m
- [ ] POST ke Antares berhasil (cek log)
- [ ] Flag `notified` mencegah spam
- [ ] Reset notified ketika menjauh > 300m
- [ ] Command `/stop_tracking` berfungsi

### Testing Fall Detection
- [ ] `get_fall_status()` return correct format
- [ ] Deteksi 'fall' = 'yes'
- [ ] Deteksi 'jatuh' = 'ya'
- [ ] Deteksi 'fall_detected' = True
- [ ] Return location dan severity jika ada jatuh
- [ ] Handle no data dengan message yang jelas

### Testing Antares Integration
- [ ] POST format sesuai m2m:cin structure
- [ ] Header `xmlns:m2m` ada
- [ ] Field `cnf` = "application/json"
- [ ] Field `con` berisi JSON string
- [ ] Response 200/201 dari Antares
- [ ] GET latest data berfungsi
- [ ] Validate device berfungsi

---

## 🐛 Known Issues & Solutions

### Issue 1: Notifikasi tidak terkirim
**Symptoms:**
- Log: `✗ Gagal kirim data ke nino_001: 401`
- Parent dapat message "⚠️ Gagal mengirim notifikasi ke device"

**Solution:**
```bash
# Cek ANTARES_ACCESS_KEY di .env
cat .env | grep ANTARES_ACCESS_KEY

# Test validate device
python -c "from antares_api import antares_api; print(antares_api.validate_device('nino_001'))"
```

---

### Issue 2: Jarak tidak dihitung
**Symptoms:**
- Tidak ada update "📍 Jarak ke sekolah"
- Location sharing sudah aktif tapi bot tidak respond

**Solution:**
```bash
# 1. Cek apakah tracking aktif
# Pastikan dapat message "📍 Tracking Lokasi Aktif"

# 2. Pastikan SHARE LIVE LOCATION, bukan Send Current Location
# Share Live Location akan kirim update berkala
# Send Current Location hanya sekali

# 3. Cek handler terdaftar
python -c "from bot import *; print('Location handler registered')"
```

---

### Issue 3: Koordinat sekolah salah
**Symptoms:**
- Jarak selalu > 1000km
- Notifikasi tidak pernah triggered

**Solution:**
```bash
# 1. Verifikasi koordinat di .env
python -c "from config import *; print(f'School: {SCHOOL_LATITUDE}, {SCHOOL_LONGITUDE}')"

# 2. Cek di Google Maps
# Paste koordinat: -7.491355192520788, 112.66926480984463
# Pastikan lokasi benar

# 3. Update .env dengan koordinat yang benar
nano .env
```

---

## 📊 Monitoring & Debugging

### Enable Debug Logging
```python
# File: bot.py
import logging

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG  # Ubah ke DEBUG untuk detail log
)
```

### Log yang Perlu Diperhatikan
```bash
# POST success
✓ Data berhasil dikirim ke nino_001: {'posisi_ortu_dekat': 'ya', 'device_id': 'nino_001'}

# POST failed
✗ Gagal kirim data ke nino_001: 401
Error sending data: ...

# Location update
Jarak ke sekolah: 350 meter

# Notification sent
Orang tua sudah dekat!
```

---

## 🔄 Alur Lengkap Sistem

```
1. Parent Register
   ↓
2. Setup Relasi (Parent-Child-Device)
   ↓
3. Parent: /track_jemput
   ↓
4. Parent: Share Live Location
   ↓
5. Bot: Receive location update
   ↓
6. Bot: Calculate distance (Haversine)
   ↓
7. Distance ≤ 200m?
   ↓ Yes
8. Bot → Antares API (POST)
   ↓
9. Antares → ESP32 Device
   ↓
10. ESP32: Trigger notification (buzzer/LED)
   ↓
11. Child: Tahu orang tua sudah dekat
   ↓
12. Parent: Terima konfirmasi via Telegram
```

---

## 📝 Next Steps

### Untuk Production
1. **Setup SSL untuk Webhook:**
   ```bash
   # Install certbot
   sudo apt install certbot
   
   # Generate SSL certificate
   sudo certbot certonly --standalone -d yourdomain.com
   ```

2. **Deploy ke Server:**
   ```bash
   # Menggunakan systemd service
   sudo nano /etc/systemd/system/iot-school-bot.service
   
   # Enable dan start service
   sudo systemctl enable iot-school-bot
   sudo systemctl start iot-school-bot
   ```

3. **Monitoring:**
   ```bash
   # Install monitoring tools
   pip install prometheus-client
   
   # Setup Grafana dashboard
   # untuk monitoring distance, notifications, dll
   ```

### Untuk Enhancement
1. **Notifikasi ke Guru:**
   - Ketika parent jemput, guru juga dapat notifikasi
   - Status pickup di dashboard guru

2. **History Tracking:**
   - Save history jarak dan waktu
   - Analytics waktu rata-rata jemput
   - Pattern recognition

3. **Multiple Pickup Points:**
   - Support lebih dari 1 lokasi jemput
   - Geofencing untuk area aman

4. **ESP32 Integration:**
   - Code Arduino untuk receive POST dari Antares
   - Trigger buzzer/LED saat notifikasi
   - Display OLED message

---

## 📚 Referensi

### Antares Documentation
- API Reference: https://antares.id/id/docs.html
- OneM2M Standard: http://www.onem2m.org/

### Telegram Bot API
- Location Updates: https://core.telegram.org/bots/api#location
- Live Location: https://core.telegram.org/bots/api#sendlocation

### Haversine Formula
- Wikipedia: https://en.wikipedia.org/wiki/Haversine_formula
- Implementation: https://www.movable-type.co.uk/scripts/latlong.html

---

**Update:** 2024  
**Version:** 1.0  
**Status:** ✅ Ready for Testing
