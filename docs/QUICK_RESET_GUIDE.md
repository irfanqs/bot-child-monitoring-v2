# 🚀 QUICK START - BOT RESET FEATURE

## Command Baru: `/reset`

### User yang SALAH DAFTAR bisa reset sendiri!

---

## 🎯 USE CASE

| Masalah | Solusi |
|---------|--------|
| Salah pilih nama saat registrasi | `/reset` → Daftar ulang |
| Salah pilih role (Guru/Ortu/Murid) | `/reset` → Pilih role yang benar |
| Ganti HP baru, perlu pindah akun | `/reset` di HP lama → Daftar di HP baru |

---

## 📱 CARA PAKAI

```
1. User ketik: /reset
2. Bot tampilkan konfirmasi dengan 2 button
3. User klik "Ya" → ✅ Reset berhasil
4. User ketik /start → Daftar ulang
```

---

## ⚠️ YANG TERHAPUS

✅ `telegram_id` → NULL (bisa registrasi ulang)  
✅ Relasi dengan murid/guru/ortu → DIHAPUS  
✅ Relasi dengan IoT device → DIHAPUS  

❌ Nama & data profil → TETAP ADA (tidak dihapus)

---

## 🔧 FILES YANG DIUBAH

1. **handlers/common.py** - Tambah `reset_command()` & `reset_confirmation()`
2. **bot.py** - Register handler `/reset` dan callback button
3. **FITUR_RESET.md** - Dokumentasi lengkap
4. **QUICK_RESET_GUIDE.md** - Panduan cepat (file ini)

---

## ✅ TESTING

```bash
# 1. Jalankan bot
python bot.py

# 2. Di Telegram, test flow:
/start → Pilih role → Pilih nama → ✅ Terdaftar
/status → Cek data
/reset → Konfirmasi → Ya → ✅ Reset berhasil
/start → Daftar ulang
```

---

## 📊 FLOW DIAGRAM

```
User Salah Daftar
       ↓
   Ketik /reset
       ↓
Bot tampil konfirmasi:
[Ya, Reset] [Tidak, Batalkan]
       ↓
   Klik "Ya"
       ↓
telegram_id = NULL
relasi = DIHAPUS
       ↓
   Ketik /start
       ↓
Nama muncul di list lagi
       ↓
Pilih nama yang BENAR
       ↓
✅ BERHASIL!
```

---

## 🎓 ADMIN NOTES

Setelah user reset & re-registrasi:
- Admin perlu setup **relasi ulang**
- Gunakan Python console untuk link murid-ortu-guru
- Cek dengan `/status` apakah relasi sudah benar

---

**KESIMPULAN:** User sekarang bisa self-service untuk perbaiki kesalahan registrasi! 🎉
