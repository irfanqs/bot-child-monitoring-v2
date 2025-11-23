# ✅ SELESAI - Integrasi Antares dengan Format POST/GET

## 🎯 Yang Sudah Disesuaikan

### 1. ✅ POST Method - Notifikasi "Orang Tua Dekat"

**File:** `antares_api.py`

**Format POST yang Anda berikan:**
```python
payload = {
    "m2m:cin": {
        "xmlns:m2m": "http://www.onem2m.org/xml/protocols",
        "cnf": "application/json",
        "con": "{\"posisi_ortu_dekat\":\"ya\", \"device_id\":\"nino_001\"}"
    }
}
```

**Implementasi:**
- Method `send_data(device_id, data)` - Kirim data dengan format POST Antares
- Method `send_parent_nearby(device_id)` - Shortcut untuk kirim "posisi_ortu_dekat: ya"

**Cara kerja:**
```python
# Otomatis dipanggil saat parent dalam radius 200m
antares_api.send_parent_nearby("nino_001")

# Akan kirim POST:
{
    "posisi_ortu_dekat": "ya",
    "device_id": "nino_001"
}
```

---

### 2. ✅ GET Method - Deteksi Jatuh

**File:** `antares_api.py`

**Implementasi:**
```python
def get_fall_status(self, device_id):
    """
    Cek status jatuh dari device
    
    Returns:
        {
            "fall_detected": True/False,
            "device_id": "nino_001",
            "timestamp": "...",
            "location": "...",
            "severity": "high"
        }
    """
```

**Support format data:**
- `'fall': 'yes'` → fall_detected = True
- `'jatuh': 'ya'` → fall_detected = True
- `'fall_detected': True` → fall_detected = True

**Penggunaan:**
```python
from antares_api import antares_api

status = antares_api.get_fall_status("nino_001")
if status['fall_detected']:
    print(f"⚠️ JATUH! Lokasi: {status['location']}")
```

---

### 3. ✅ Handler Location Tracking Real-time

**File:** `handlers/parent.py`

**3 Handler baru:**

#### a. `/track_jemput` - Start tracking
```
Orang tua ketik: /track_jemput
Bot reply: Instruksi share live location
```

#### b. Auto handle location update
```
Parent share live location
↓
Bot hitung jarak (Haversine formula)
↓
Update: "📍 Jarak ke sekolah: 350 meter"
↓
Jika ≤ 200m:
  → POST ke Antares
  → Notifikasi ke parent
```

#### c. `/stop_tracking` - Stop tracking
```
Orang tua ketik: /stop_tracking
Bot reply: Tracking dihentikan
```

**Fitur:**
- Hitung jarak real-time dengan Haversine formula
- Update jarak setiap perubahan lokasi
- Notifikasi otomatis saat ≤ 200m
- Anti-spam: hanya notif sekali sampai menjauh > 300m
- Reset notified flag jika parent menjauh

---

### 4. ✅ Konfigurasi Koordinat Sekolah

**File:** `config.py`
```python
SCHOOL_LATITUDE = float(os.getenv('SCHOOL_LATITUDE', '-7.491355192520788'))
SCHOOL_LONGITUDE = float(os.getenv('SCHOOL_LONGITUDE', '112.66926480984463'))
PROXIMITY_RADIUS_KM = float(os.getenv('PROXIMITY_RADIUS_KM', '0.2'))  # 200m
```

**File:** `.env`
```env
SCHOOL_LATITUDE=-7.491355192520788
SCHOOL_LONGITUDE=112.66926480984463
PROXIMITY_RADIUS_KM=0.2
```

---

### 5. ✅ Update Bot Handler

**File:** `bot.py`

**Handler terdaftar:**
```python
application.add_handler(CommandHandler('track_jemput', start_location_sharing))
application.add_handler(CommandHandler('stop_tracking', stop_location_sharing))
application.add_handler(MessageHandler(filters.LOCATION, handle_location_update))
```

---

## 🚀 Cara Menggunakan

### Untuk Orang Tua:

**1. Start tracking:**
```
/track_jemput
```

**2. Share live location:**
- Klik 📎 (attachment)
- Location → Share Live Location
- Pilih durasi 15 menit+

**3. Lihat update jarak:**
```
📍 Jarak ke sekolah: 350 meter
Target: 200 meter
```

**4. Otomatis notifikasi saat dekat:**
```
✅ Orang tua sudah dekat!

Notifikasi telah dikirim ke device Nino Ahmad.
Jarak Anda: 180 meter dari sekolah.
```

**5. Stop tracking:**
```
/stop_tracking
```

---

## 🧪 Testing

### Test 1: POST ke Antares
```python
from antares_api import antares_api

# Test kirim notifikasi jemput
result = antares_api.send_parent_nearby("nino_001")
print(f"Result: {result}")

# Expected: True
# Log: ✓ Data berhasil dikirim ke nino_001: {'posisi_ortu_dekat': 'ya', ...}
```

### Test 2: GET status jatuh
```python
from antares_api import antares_api

# Test cek fall detection
status = antares_api.get_fall_status("nino_001")
print(status)

# Expected:
# {
#     'fall_detected': False,
#     'device_id': 'nino_001',
#     'timestamp': '...',
#     'raw_data': {...}
# }
```

### Test 3: Location tracking
```bash
# 1. Jalankan bot
python bot.py

# 2. Di Telegram:
/track_jemput

# 3. Share live location

# 4. Lihat update real-time
```

---

## 📁 File yang Diupdate

| File | Status | Perubahan |
|------|--------|-----------|
| `antares_api.py` | ✅ | POST format, GET fall status |
| `handlers/parent.py` | ✅ | 3 handler baru (track, stop, location) |
| `bot.py` | ✅ | Register handler baru |
| `config.py` | ✅ | Koordinat sekolah |
| `.env` | ✅ | SCHOOL_LATITUDE, SCHOOL_LONGITUDE |
| `PANDUAN_LOCATION_TRACKING.md` | ✅ | Dokumentasi lengkap |
| `UPDATE_ANTARES.md` | ✅ | Summary update |

---

## 📖 Dokumentasi Lengkap

Lihat file:
- **`PANDUAN_LOCATION_TRACKING.md`** - Panduan lengkap location tracking
- **`UPDATE_ANTARES.md`** - Detail update dan testing guide

---

## ✅ Checklist

- [x] POST format sesuai m2m:cin dengan xmlns:m2m
- [x] Method send_parent_nearby() untuk notifikasi jemput
- [x] GET method get_fall_status() untuk deteksi jatuh
- [x] Handler /track_jemput untuk start tracking
- [x] Handler /stop_tracking untuk stop tracking
- [x] Handler auto untuk location update
- [x] Haversine formula untuk hitung jarak
- [x] Notifikasi otomatis saat ≤ 200m
- [x] Anti-spam dengan flag notified
- [x] Konfigurasi koordinat sekolah di .env
- [x] Dokumentasi lengkap

---

**Status:** ✅ SELESAI - Siap untuk testing!

**Next:** Jalankan bot dan test dengan `/track_jemput`
