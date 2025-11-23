# 📚 DOKUMENTASI - BOT MONITORING ANAK (UPDATE)

## 🎯 PERUBAHAN KONSEP

### Sebelum:
- User mengetik nama manual
- User mengetik Telegram ID orang lain

### Sesudah:
- ✅ User memilih nama dari list yang sudah disiapkan
- ✅ Menggunakan Inline Keyboard Button
- ✅ Admin mengatur relasi antara murid-orang tua-guru

---

## 📝 DATA HARDCODE

File: **`data.py`**

### Edit Data:
Buka file `data.py` dan edit list berikut:

```python
# Contoh edit GURU_LIST:
GURU_LIST = [
    {
        "id": "guru_1",
        "nama": "Ibu Sarah Wijaya",
        "mata_pelajaran": "Matematika",
        "telegram_id": None
    },
    # Tambahkan guru lain di sini...
]

# Contoh edit MURID_LIST:
MURID_LIST = [
    {
        "id": "murid_1",
        "nama": "Andi Pratama",
        "kelas": "5A",
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    },
    # Tambahkan murid lain...
]

# Contoh edit ORANG_TUA_LIST:
ORANG_TUA_LIST = [
    {
        "id": "ortu_1",
        "nama": "Bapak Agus Pratama",
        "telegram_id": None,
        "anak_ids": []
    },
    # Tambahkan orang tua lain...
]
```

---

## 🚀 CARA MENJALANKAN BOT

### 1. Pastikan Virtual Environment Aktif
```bash
cd /Users/irfanqobus/Desktop/abmas-nino/bot-child-monitoring/struktur_baru
source venv/bin/activate
```

### 2. Jalankan Bot
```bash
python bot.py
```

---

## 👥 CARA PENGGUNAAN

### A. REGISTRASI USER

1. **User buka bot dan ketik `/start`**
2. **Bot menampilkan 3 tombol:**
   - 👨‍👩‍👧 Orang Tua
   - 👨‍🏫 Guru  
   - 👶 Murid

3. **User klik salah satu role**
4. **Bot menampilkan daftar nama** (dari data.py) yang belum terdaftar
5. **User klik nama mereka**
6. **✅ Registrasi selesai!**

### B. SETUP RELASI (ADMIN)

Setelah semua user terdaftar, admin perlu mengatur koneksi:

#### Cara Manual via Python:
```python
# Jalankan Python di terminal
python

# Import fungsi
from data import *

# 1. Hubungkan Murid dengan Orang Tua
link_murid_to_ortu("murid_1", "ortu_1")
# Output: True jika berhasil

# 2. Hubungkan Murid dengan Guru
link_murid_to_guru("murid_1", "guru_1")

# 3. Set Device untuk Murid
set_device_to_murid("murid_1", "ESP32_001")

# 4. Cek hasil
murid = get_murid_by_id("murid_1")
print(murid)
```

#### Cara via Bot (Command):
```
/setup_connections
```
Kemudian ikuti instruksi di bot untuk:
- Pilih murid
- Pilih hubungkan dengan orang tua
- Pilih hubungkan dengan guru
- Set device IoT

---

## 📋 COMMAND YANG TERSEDIA

### Semua Role:
- `/start` - Registrasi/memulai bot
- `/help` - Lihat bantuan
- `/status` - Cek status akun

### Orang Tua:
- `/my_children` - Lihat data anak
- `/device_status` - Status IoT device
- `/send_pickup` - Kirim notifikasi jemput

### Guru:
- `/my_students` - Lihat daftar murid
- `/broadcast` - Kirim pesan ke semua orang tua

### Admin:
- `/setup_connections` - Setup relasi murid-ortu-guru

---

## 🔧 STRUKTUR FILE BARU

```
struktur_baru/
├── data.py              ← DATA HARDCODE (EDIT DI SINI!)
├── bot.py
├── config.py
├── database.py
├── antares_api.py
├── handlers/
│   ├── common.py        ← Handler baru dengan Inline Keyboard
│   ├── admin.py         ← Handler untuk setup relasi
│   ├── parent.py
│   ├── teacher.py
│   └── child.py
└── requirements.txt
```

---

## ⚙️ CONTOH SCENARIO LENGKAP

### 1. PERSIAPAN DATA
Edit `data.py`:
```python
GURU_LIST = [{"id": "guru_1", "nama": "Pak Budi", ...}]
MURID_LIST = [{"id": "murid_1", "nama": "Andi", ...}]
ORANG_TUA_LIST = [{"id": "ortu_1", "nama": "Pak Agus", ...}]
```

### 2. JALANKAN BOT
```bash
source venv/bin/activate
python bot.py
```

### 3. USER REGISTRASI
- Pak Budi (Guru) → `/start` → Pilih "Guru" → Pilih "Pak Budi"
- Pak Agus (Ortu) → `/start` → Pilih "Orang Tua" → Pilih "Pak Agus"
- Andi (Murid) → `/start` → Pilih "Murid" → Pilih "Andi"

### 4. ADMIN SETUP RELASI
```python
# Via Python console
from data import *
link_murid_to_ortu("murid_1", "ortu_1")  # Hubungkan Andi ke Pak Agus
link_murid_to_guru("murid_1", "guru_1")  # Hubungkan Andi ke Pak Budi
set_device_to_murid("murid_1", "ESP32_001")  # Set device untuk Andi
```

### 5. CEK STATUS
Setiap user bisa ketik `/status` untuk melihat koneksi mereka.

---

## 💡 TIPS

1. **Tambah Data Baru**: Edit file `data.py`, tambahkan dict baru ke list
2. **Reset Data**: Hapus isi `telegram_id` di `data.py`, user bisa registrasi ulang
3. **Cek Koneksi**: Gunakan `/status` untuk verify
4. **Debugging**: Lihat log di terminal saat bot running

---

## ❓ FAQ

**Q: Bagaimana menambah murid baru?**
A: Edit `data.py`, tambahkan dict baru di `MURID_LIST`

**Q: User salah pilih nama, bagaimana reset?**
A: Edit `data.py`, ubah `telegram_id` menjadi `None`

**Q: Bagaimana mengatur relasi?**
A: Gunakan fungsi di `data.py` atau command `/setup_connections`

**Q: Apakah data tersimpan permanen?**
A: Data di memory, restart bot akan reset. Untuk permanent, perlu tambah persistensi (JSON/database).

---

## 📞 SUPPORT

Jika ada pertanyaan, silakan hubungi admin atau check file:
- `data.py` - untuk edit data
- `handlers/common.py` - untuk logic registrasi
- `handlers/admin.py` - untuk setup relasi

---

**Selamat menggunakan! 🎉**
