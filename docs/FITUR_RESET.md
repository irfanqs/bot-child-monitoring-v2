# 🔄 FITUR RESET REGISTRASI

## ✅ Fitur Baru: Reset untuk User yang Salah Daftar

Ketika user salah memilih nama atau role saat registrasi, mereka bisa **reset registrasi** dan mendaftar ulang!

---

## 🎯 **KAPAN MENGGUNAKAN RESET?**

### **Scenario 1: Salah Pilih Nama**
```
User "Pak Joko" tidak sengaja klik nama "Bu Sri" → /reset → Daftar ulang dengan benar
```

### **Scenario 2: Salah Pilih Role**
```
User adalah Guru tapi klik "Orang Tua" → /reset → Pilih "Guru" 
```

### **Scenario 3: Registrasi Ganda**
```
User sudah daftar di HP lama, sekarang ganti HP baru → /reset di HP lama → Daftar di HP baru
```

---

## 📱 **CARA MENGGUNAKAN RESET**

### **Step 1: User Ketik Command**
```
/reset
```

### **Step 2: Bot Tampilkan Konfirmasi**
```
⚠️ KONFIRMASI RESET REGISTRASI

Nama: Latifatuz zuhriyah,S.Pd
Role: GURU

Apakah Anda yakin ingin menghapus registrasi ini?
Setelah di-reset, Anda bisa mendaftar ulang dengan data yang benar.

⚠️ PERINGATAN: Relasi dengan murid/orang tua/guru juga akan dihapus!

[✅ Ya, Reset Registrasi Saya]  [❌ Tidak, Batalkan]
```

### **Step 3a: User Klik "Ya"**
```
✅ RESET BERHASIL!

Nama: Latifatuz zuhriyah,S.Pd
Role: GURU

Registrasi Anda telah dihapus dari sistem.
Gunakan /start untuk mendaftar ulang dengan data yang benar.
```

### **Step 3b: User Klik "Tidak"**
```
✅ Reset dibatalkan.

Registrasi Anda tetap tersimpan.
```

---

## 🔧 **APA YANG TERJADI SAAT RESET?**

### **Untuk GURU:**
- ✅ `telegram_id` → NULL (dihapus)
- ✅ Relasi dengan murid → DIHAPUS (murid.teacher_id = NULL)
- ✅ Nama & data lain tetap di database
- ✅ Bisa registrasi ulang dengan `/start`

### **Untuk ORANG TUA:**
- ✅ `telegram_id` → NULL (dihapus)
- ✅ Relasi dengan anak → DIHAPUS (child.parent_id = NULL)
- ✅ Nama & data lain tetap di database
- ✅ Bisa registrasi ulang dengan `/start`

### **Untuk MURID:**
- ✅ `telegram_id` → NULL (dihapus)
- ✅ Relasi dengan orang tua → DIHAPUS (parent_id = NULL)
- ✅ Relasi dengan guru → DIHAPUS (teacher_id = NULL)
- ✅ Relasi dengan device IoT → DIHAPUS (iot_device_id = NULL)
- ✅ Nama & data lain tetap di database
- ✅ Bisa registrasi ulang dengan `/start`

---

## 🛡️ **KEAMANAN & VALIDASI**

### **Proteksi 1: Harus Sudah Terdaftar**
```python
# Jika user belum terdaftar:
❌ Anda belum terdaftar.
Gunakan /start untuk memulai registrasi.
```

### **Proteksi 2: Konfirmasi dengan Inline Button**
- Tidak bisa reset dengan ketik text
- Harus klik button "Ya" untuk konfirmasi
- Ada button "Tidak" untuk batalkan

### **Proteksi 3: Relasi Otomatis Terhapus**
- Semua relasi parent-child-teacher dihapus
- Mencegah data orphan di database
- User bisa setup relasi ulang setelah re-registrasi

---

## 📊 **DATABASE CHANGES**

### **Before Reset:**
```sql
SELECT * FROM teachers WHERE telegram_id = '123456789';
-- telegram_id: 123456789
-- name: Latifatuz zuhriyah,S.Pd

SELECT * FROM children WHERE teacher_id = 1;
-- child.teacher_id: 1
```

### **After Reset:**
```sql
SELECT * FROM teachers WHERE id = 1;
-- telegram_id: NULL
-- name: Latifatuz zuhriyah,S.Pd (masih ada!)

SELECT * FROM children WHERE teacher_id = 1;
-- (empty) - relasi sudah dihapus
```

---

## 🎓 **CONTOH LENGKAP**

### **Scenario: Guru Salah Pilih Nama**

**Day 1: Registrasi Salah**
```
User Telegram ID: 123456789
User SEHARUSNYA: Pak Joko (Guru Matematika)
User KLIK: Bu Sri (Guru Bahasa)

❌ Salah!
```

**Day 2: User Sadar & Reset**
```
/reset

⚠️ Konfirmasi:
Nama: Bu Sri
Role: GURU

[Ya] ← User klik ini

✅ RESET BERHASIL!
```

**Day 3: Registrasi Ulang**
```
/start
→ Pilih "Guru"
→ Pilih "Pak Joko" ✅ BENAR!

✅ Registrasi Berhasil!
Nama: Pak Joko
Role: GURU
```

---

## 🔄 **INTEGRATION DENGAN SISTEM**

### **Update di `handlers/common.py`**
```python
async def reset_command(update, context):
    # 1. Cek apakah user terdaftar
    # 2. Tampilkan konfirmasi dengan inline button
    # 3. Tunggu callback

async def reset_confirmation(update, context):
    # 1. Parse callback (yes/no)
    # 2. Jika yes → Hapus telegram_id & relasi
    # 3. Jika no → Batalkan
    # 4. Commit ke database
```

### **Update di `bot.py`**
```python
# Import reset handlers
from handlers.common import reset_command, reset_confirmation

# Register handlers
application.add_handler(CommandHandler('reset', reset_command))
application.add_handler(CallbackQueryHandler(reset_confirmation, pattern="^confirm_reset_"))
```

### **Update Help Command**
```
/reset - Reset registrasi (jika salah daftar)
```

---

## ✅ **TESTING CHECKLIST**

- [ ] User belum daftar → `/reset` → Error message ✅
- [ ] User sudah daftar (Guru) → `/reset` → Konfirmasi tampil ✅
- [ ] Klik "Tidak" → Reset dibatalkan ✅
- [ ] Klik "Ya" → telegram_id jadi NULL ✅
- [ ] Relasi dengan murid terhapus ✅
- [ ] `/start` lagi → Nama muncul di list ✅
- [ ] Registrasi ulang → Berhasil ✅

---

## 🚨 **IMPORTANT NOTES**

⚠️ **Reset TIDAK menghapus data user dari database!**
- Hanya menghapus `telegram_id` (set ke NULL)
- Nama, nomor telepon, dll tetap ada
- User bisa re-registrasi dengan data sama

⚠️ **Reset MENGHAPUS semua relasi!**
- Guru → Murid (dihapus)
- Orang Tua → Anak (dihapus)
- Murid → Device IoT (dihapus)
- Harus setup ulang setelah re-registrasi

⚠️ **Admin perlu aware!**
- Jika ada user reset, admin harus setup relasi ulang
- Gunakan `/status` untuk cek relasi
- Gunakan Python console untuk re-link

---

## 🎉 **KESIMPULAN**

Fitur reset ini membantu user yang salah daftar untuk:
1. ✅ Hapus registrasi lama
2. ✅ Daftar ulang dengan benar
3. ✅ Tidak perlu kontak admin
4. ✅ Self-service & user-friendly

**Command:** `/reset`  
**Keamanan:** Konfirmasi inline button  
**Impact:** Hapus telegram_id & relasi, bisa re-registrasi
