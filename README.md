# 🎓 IoT School Bot - Bot Telegram Monitoring Anak

Bot Telegram untuk monitoring anak yang terintegrasi dengan alat IoT untuk deteksi jatuh dan notifikasi jemput.

## 📋 Fitur

### Untuk Orang Tua
- ✅ Registrasi dan koneksi dengan anak
- 📱 Registrasi alat IoT untuk monitoring
- 🚨 Notifikasi otomatis saat anak jatuh
- 🚗 Kirim notifikasi jemput ke anak
- 📊 Cek status device IoT
- 👨‍🏫 Koneksi dengan guru

### Untuk Guru
- ✅ Registrasi sebagai guru
- 👨‍👩‍👧 Kelola daftar murid
- 📢 Broadcast pesan ke orang tua semua murid
- 🚨 Terima notifikasi jika murid jatuh

### Untuk Anak
- ✅ Registrasi akun
- 🔔 Terima notifikasi jemput
- 📱 Terhubung dengan orang tua dan guru

## 🛠️ Tech Stack

- **Bot Framework**: python-telegram-bot
- **Database**: SQLite + SQLAlchemy ORM
- **IoT Platform**: Antares (Indonesia IoT Platform)
- **Webhook Server**: Flask
- **Language**: Python 3.8+

## 📁 Struktur Project

```
iot-school-bot/
├── bot.py                  # Main bot file (RUN THIS!)
├── webhook.py              # Webhook server untuk Antares
├── config.py               # Configuration
├── database.py             # Database models
├── antares_api.py          # Antares API integration
├── requirements.txt        # Dependencies
├── .env                    # Environment variables
├── .env.example            # Example env file
└── handlers/
    ├── common.py           # Common handlers (start, help, status)
    ├── parent.py           # Parent-specific handlers
    └── teacher.py          # Teacher-specific handlers
```

## 🚀 Cara Install & Run

### 1. Clone atau Download Project

```bash
git clone <repo-url>
cd iot-school-bot
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

Copy file `.env.example` menjadi `.env`:

```bash
cp .env.example .env
```

Edit file `.env` dan isi dengan kredensial Anda:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
ANTARES_ACCESS_KEY=your_antares_access_key
ANTARES_APP_NAME=your_antares_app_name
```

**Cara mendapatkan Telegram Bot Token:**
1. Buka [@BotFather](https://t.me/botfather) di Telegram
2. Ketik `/newbot`
3. Ikuti instruksi dan dapatkan token

**Cara mendapatkan Antares Credentials:**
1. Daftar di [Antares](https://platform.antares.id/)
2. Buat aplikasi baru
3. Dapatkan Access Key dari dashboard

### 4. Jalankan Bot

```bash
python bot.py
```

Anda akan melihat output:
```
🔧 Initializing database...
✅ Database berhasil diinisialisasi!
🤖 Starting bot...
✅ Bot is running!
Press Ctrl+C to stop
```

### 5. (Opsional) Jalankan Webhook Server

Untuk menerima notifikasi real-time dari Antares:

```bash
python webhook.py
```

**Note:** Untuk production, Anda perlu deploy webhook server dan setup URL webhook di Antares.

## 📱 Cara Menggunakan Bot

### Registrasi Orang Tua

1. Buka bot Telegram Anda
2. Ketik `/start`
3. Pilih "👨‍👩‍👧 Orang Tua"
4. Masukkan nama Anda
5. Gunakan `/register_child` untuk mendaftarkan anak
6. Gunakan `/register_device` untuk mendaftarkan alat IoT

### Registrasi Guru

1. Ketik `/start`
2. Pilih "👨‍🏫 Guru"
3. Masukkan nama Anda
4. Gunakan `/add_student` untuk menambah murid

### Registrasi Anak

1. Ketik `/start`
2. Pilih "👶 Anak"
3. Masukkan nama
4. Minta orang tua untuk koneksi dengan `/register_child`

## 🔧 Daftar Command

### Umum
- `/start` - Memulai bot/registrasi
- `/help` - Menampilkan bantuan
- `/status` - Cek status akun
- `/cancel` - Batalkan proses

### Orang Tua
- `/register_child` - Daftarkan anak
- `/register_device` - Daftarkan alat IoT
- `/device_status` - Status alat IoT
- `/send_pickup` - Kirim notifikasi jemput
- `/connect_teacher` - Hubungkan dengan guru

### Guru
- `/my_students` - Daftar murid
- `/add_student` - Tambah murid
- `/broadcast` - Kirim pesan ke semua orang tua

## 🔌 Integrasi dengan Antares

### Format Data dari Device IoT

Device IoT Anda harus mengirim data dengan format JSON:

```json
{
  "device_id": "smart_badge_001",
  "fall_detected": true,
  "severity": "medium",
  "location": "Ruang Kelas 3A"
}
```

**Field yang tersedia:**
- `fall_detected` (boolean): true jika terdeteksi jatuh
- `severity` (string): "low", "medium", atau "high"
- `location` (string, optional): lokasi kejadian

### Setup Webhook di Antares

1. Login ke dashboard Antares
2. Pilih device Anda
3. Buka tab "Subscription"
4. Tambahkan webhook URL: `https://your-domain.com/webhook/antares`

## 🗄️ Database Schema

### Tabel: iot_devices
- id (Primary Key)
- device_id (Unique)
- device_name
- is_active
- registered_at

### Tabel: children
- id (Primary Key)
- telegram_id (Unique)
- name
- parent_id (Foreign Key)
- teacher_id (Foreign Key)
- iot_device_id (Foreign Key, Unique)

### Tabel: parents
- id (Primary Key)
- telegram_id (Unique)
- name
- phone

### Tabel: teachers
- id (Primary Key)
- telegram_id (Unique)
- name
- subject

### Tabel: fall_events
- id (Primary Key)
- child_id (Foreign Key)
- timestamp
- severity
- location
- notified

## 🚀 Deployment

### Rekomendasi Platform:

1. **Railway.app** (Recommended)
   - Deploy bot dan webhook dalam 1 service
   - Gratis untuk usage terbatas
   - Auto SSL untuk webhook

2. **Fly.io**
   - Deploy gratis dengan resources terbatas
   - Support untuk background processes

3. **VPS (Contabo, DigitalOcean)**
   - Full control
   - Butuh setup manual

### Deploy ke Railway:

1. Push code ke GitHub
2. Connect Railway dengan GitHub repo
3. Set environment variables di Railway dashboard
4. Deploy!

## 🐛 Troubleshooting

### Bot tidak merespon
- Pastikan bot token benar
- Cek apakah bot.py sedang running
- Cek logs untuk error

### Device IoT tidak terdaftar
- Pastikan device ID benar
- Cek Antares access key
- Cek koneksi internet

### Webhook tidak menerima notifikasi
- Pastikan webhook server running
- Cek URL webhook di Antares
- Pastikan URL accessible dari internet (gunakan ngrok untuk testing)

### Error database
- Hapus file `iot_school_bot.db` dan restart bot
- Database akan dibuat ulang otomatis

## 📝 TODO / Improvement Ideas

- [ ] Add multi-language support
- [ ] Add location tracking dengan GPS
- [ ] Add history viewer untuk fall events
- [ ] Add export report fitur
- [ ] Add admin panel
- [ ] Add notification preferences
- [ ] Add multiple children per parent support

## 📄 License

MIT License - Feel free to use and modify!

## 🤝 Contributing

Pull requests are welcome! Untuk perubahan besar, mohon buka issue terlebih dahulu.

## 👨‍💻 Author

Dibuat dengan ❤️ untuk monitoring keamanan anak di sekolah.

---

**Need Help?** Buka issue di GitHub atau hubungi developer.