# 🌐 PANDUAN WEBHOOK ANTARES

## 📋 **APA ITU WEBHOOK?**

Webhook adalah server yang **menerima data real-time** dari Antares IoT Platform ketika ESP32 mengirim data (jatuh terdeteksi, lokasi, dll).

---

## 🚀 **CARA MENJALANKAN WEBHOOK**

### **1. Install Dependencies (Jika Belum)**

```bash
pip install flask
```

Atau jika pakai virtual environment:
```bash
source venv/bin/activate
pip install flask
```

---

### **2. Jalankan Webhook Server**

```bash
python webhook_server.py
```

Output:
```
============================================================
🚀 WEBHOOK SERVER STARTING
============================================================
📡 Listening on: http://0.0.0.0:5000
🔗 Antares endpoint: http://0.0.0.0:5000/webhook/antares
🧪 Test endpoint: http://0.0.0.0:5000/webhook/test
❤️  Health check: http://0.0.0.0:5000/health
============================================================

 * Running on http://0.0.0.0:5000
```

**Server sekarang siap menerima data dari Antares!** ✅

---

## 🔧 **SETUP DI ANTARES PLATFORM**

### **Step 1: Buka Dashboard Antares**
https://console.antares.id/

### **Step 2: Buat Subscription (Webhook)**

1. Pilih **Application** Anda
2. Pilih **Device** (misal: ESP32_001)
3. Klik tab **"Subscription"**
4. Klik **"Add Subscription"**

### **Step 3: Konfigurasi Subscription**

**Subscription Name:** `nino-webhook`

**Notification URI:** 
```
http://YOUR_PUBLIC_IP:5000/webhook/antares
```

**Contoh:**
- Localhost (testing): `http://localhost:5000/webhook/antares`
- Public IP: `http://203.123.45.67:5000/webhook/antares`
- Ngrok (untuk development): `https://abc123.ngrok.io/webhook/antares`

**Event Type:** `CreateCI` (setiap data baru dikirim)

Klik **Save**!

---

## 🧪 **TESTING WEBHOOK**

### **Test 1: Health Check**

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-24T10:30:00",
  "service": "Antares Webhook Server"
}
```

### **Test 2: Test Endpoint**

```bash
curl -X POST http://localhost:5000/webhook/test \
  -H "Content-Type: application/json" \
  -d '{"test": "data"}'
```

Response:
```json
{
  "status": "success",
  "received": {"test": "data"}
}
```

### **Test 3: Simulate Fall Event**

```bash
curl -X POST http://localhost:5000/webhook/antares \
  -H "Content-Type: application/json" \
  -d '{
    "m2m:sgn": {
      "nev": {
        "rep": {
          "m2m:cin": {
            "con": {
              "type": "fall",
              "severity": "high",
              "location": "Ruang Kelas 1A",
              "fall_detected": true
            }
          },
          "sur": "/antares-cse/antares-id/testbeneran/ESP32_001"
        }
      }
    }
  }'
```

**Jika berhasil:**
- Server log: `🚨 FALL EVENT DETECTED!`
- Notifikasi Telegram terkirim ke orang tua & guru
- Data tersimpan di database

---

## 🔐 **EXPOSE KE PUBLIC (NGROK)**

Untuk development, gunakan **ngrok** agar Antares bisa akses localhost Anda:

### **1. Install Ngrok**
https://ngrok.com/download

### **2. Jalankan Ngrok**

```bash
ngrok http 5000
```

Output:
```
Forwarding  https://abc123.ngrok.io -> http://localhost:5000
```

### **3. Update Antares Subscription**

Gunakan URL ngrok:
```
https://abc123.ngrok.io/webhook/antares
```

---

## 📊 **FORMAT DATA DARI ANTARES**

### **Format Webhook Antares:**

```json
{
  "m2m:sgn": {
    "nev": {
      "rep": {
        "m2m:cin": {
          "con": {
            "type": "fall",
            "severity": "high",
            "location": "GPS_COORDINATES",
            "fall_detected": true,
            "timestamp": "2025-11-24T10:30:00"
          }
        },
        "sur": "/antares-cse/antares-id/APP_NAME/DEVICE_ID"
      }
    }
  }
}
```

### **Event Types:**

1. **Fall Detection:**
```json
{
  "type": "fall",
  "severity": "high|medium|low",
  "location": "koordinat atau nama lokasi",
  "fall_detected": true
}
```

2. **Location Update:**
```json
{
  "type": "location",
  "latitude": -7.491355,
  "longitude": 112.669264,
  "location": "Sekolah"
}
```

3. **Heartbeat (Device Ping):**
```json
{
  "type": "heartbeat",
  "battery": 85,
  "signal": "good"
}
```

---

## 🎯 **FLOW LENGKAP**

```
ESP32 → Antares Platform → Webhook Server → Database + Telegram
  ↓           ↓                  ↓               ↓
Sensor    Terima data      Parse & Process   Simpan & Notif
Jatuh     dari ESP32       event jatuh       ke Ortu & Guru
```

### **Detail Flow:**

1. **ESP32 deteksi jatuh** → Kirim data ke Antares
2. **Antares** → Trigger webhook ke server Anda
3. **Webhook Server:**
   - Parse data dari Antares
   - Identifikasi device_id
   - Cari murid yang pakai device
   - Simpan FallEvent ke database
   - Kirim notifikasi Telegram ke orang tua & guru
4. **Orang Tua & Guru** → Terima notifikasi real-time

---

## 🔧 **PRODUCTION DEPLOYMENT**

### **Option 1: VPS (Recommended)**

```bash
# 1. Setup di VPS (DigitalOcean, Linode, AWS EC2, dll)
ssh user@your-vps-ip

# 2. Clone project
git clone your-repo
cd bot-child-monitoring/struktur_baru

# 3. Install dependencies
pip install -r requirements.txt

# 4. Jalankan dengan PM2 atau systemd
pm2 start webhook_server.py --interpreter python3
pm2 save
pm2 startup
```

### **Option 2: Railway / Render**

Upload project ke Railway/Render dengan Procfile:
```
web: python webhook_server.py
```

---

## 📝 **MONITORING WEBHOOK**

### **Log Real-time:**

Saat webhook running, Anda akan lihat log:

```
============================================================
📡 WEBHOOK RECEIVED FROM ANTARES
============================================================
Data: {
  "m2m:sgn": {...}
}
📱 Device ID: ESP32_001
📦 Content: {"type": "fall", "severity": "high"}
👶 Murid: Achmad Khikam Al-hakim
🚨 FALL EVENT DETECTED!
📤 Mengirim notifikasi ke orang tua: Iin Indarti
📤 Mengirim notifikasi ke guru: Latifatuz zuhriyah,S.Pd
✅ Notifikasi terkirim!
```

---

## ✅ **CHECKLIST**

- [ ] Install Flask (`pip install flask`)
- [ ] Jalankan webhook server (`python webhook_server.py`)
- [ ] Server running di port 5000
- [ ] Setup ngrok (untuk testing)
- [ ] Buat subscription di Antares
- [ ] Test dengan curl
- [ ] Verifikasi notifikasi Telegram terkirim
- [ ] Device IoT sudah termapping ke murid
- [ ] Orang tua & guru sudah registrasi di bot

---

## 🚨 **TROUBLESHOOTING**

**Q: Webhook tidak menerima data?**
- Cek firewall/port 5000 terbuka
- Pastikan URL di Antares benar
- Cek log Antares subscription

**Q: Notifikasi tidak terkirim?**
- Pastikan orang tua/guru sudah registrasi (`/start`)
- Cek `telegram_id` tersimpan di database
- Cek bot token benar

**Q: Device not found?**
- Pastikan device sudah di-seed (`python seed_devices.py`)
- Device ID di Antares harus sama dengan database
- Cek mapping device-child (`python setup_relasi.py show`)

---

**SEKARANG WEBHOOK SIAP DIGUNAKAN!** 🎉

Jalankan: `python webhook_server.py`
