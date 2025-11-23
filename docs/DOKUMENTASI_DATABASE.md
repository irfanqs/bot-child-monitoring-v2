# 🎉 BOT MONITORING ANAK - FULL DATABASE VERSION

## ✅ **PERUBAHAN DARI HARDCODE KE DATABASE**

Sistem sekarang **FULL DATABASE** - Semua data tersimpan permanen di SQLite!

---

## 📊 **CARA KERJA BARU**

### **1. Setup Awal (Sekali Saja)**

```bash
cd /Users/irfanqobus/Desktop/abmas-nino/bot-child-monitoring/struktur_baru
source venv/bin/activate
python seed_data.py seed
```

Output:
```
✅ Database seeded successfully!
   - Teachers: 3
   - Parents: 6
   - Students: 6
```

### **2. Cek Data**

```bash
python seed_data.py show
```

Output akan menampilkan semua guru, orang tua, dan murid beserta status registrasinya.

---

## 🚀 **CARA MENJALANKAN BOT**

```bash
source venv/bin/activate
python bot.py
```

---

## 👥 **FLOW REGISTRASI USER**

### **User Buka Bot**

1. User ketik `/start` di Telegram
2. Bot tampilkan 3 button:
   - 👨‍👩‍👧 Orang Tua
   - 👨‍🏫 Guru
   - 👶 Murid

3. User klik salah satu role
4. Bot tampilkan daftar nama dari **DATABASE** (yang belum registrasi)
5. User klik nama mereka
6. ✅ **Telegram ID otomatis tersimpan ke database!**

### **Contoh:**
```
User "Latifatuz zuhriyah,S.Pd" → Klik "Guru" → Klik nama → 
Database update: telegram_id = "123456789"
```

---

## 🔗 **SETUP RELASI (Via Python Console)**

Setelah semua user registrasi, admin setup relasi:

```bash
source venv/bin/activate
python
```

```python
from database import get_session, Teacher, Child, Parent

session = get_session()

# 1. HUBUNGKAN MURID DENGAN ORANG TUA
child = session.query(Child).filter_by(name="Achmad Khikam Al-hakim").first()
parent = session.query(Parent).filter_by(name="Iin Indarti").first()

child.parent = parent
session.commit()

print(f"✅ {child.name} terhubung dengan {parent.name}")

# 2. HUBUNGKAN MURID DENGAN GURU
teacher = session.query(Teacher).filter_by(name="Latifatuz zuhriyah,S.Pd").first()
child.teacher = teacher
session.commit()

print(f"✅ {child.name} terhubung dengan {teacher.name}")

# 3. CEK HASIL
print(f"\n📋 Info {child.name}:")
print(f"   Orang Tua: {child.parent.name if child.parent else 'Belum'}")
print(f"   Guru: {child.teacher.name if child.teacher else 'Belum'}")

session.close()
```

---

## 🎯 **KEUNTUNGAN DATABASE**

✅ **Data permanen** - Tidak hilang saat restart  
✅ **Relasi terstruktur** - Parent-Child-Teacher tersimpan dengan benar  
✅ **Scalable** - Bisa ratusan user  
✅ **Telegram ID otomatis** - Saat user registrasi  
✅ **Query cepat** - SQLAlchemy ORM

---

## 📝 **COMMAND UTILITAS**

### **Seed Database (Isi data awal)**
```bash
python seed_data.py seed
```

### **Reset Telegram IDs (Untuk testing)**
```bash
python seed_data.py reset
```

### **Show Data**
```bash
python seed_data.py show
```

---

## 🗄️ **STRUKTUR DATABASE**

```sql
Table: teachers
- id (PK)
- telegram_id (UNIQUE, NULLABLE)
- name
- subject
- registered_at

Table: parents
- id (PK)
- telegram_id (UNIQUE, NULLABLE)
- name
- phone
- registered_at

Table: children
- id (PK)
- telegram_id (UNIQUE, NULLABLE)
- name
- parent_id (FK → parents)
- teacher_id (FK → teachers)
- iot_device_id (FK → iot_devices)
- registered_at

Table: iot_devices
- id (PK)
- device_id (UNIQUE)
- device_name
- is_active
- registered_at

Table: fall_events
- id (PK)
- child_id (FK → children)
- occurred_at
- severity
- notified
```

---

## 🔧 **EDIT DATA**

### **Tambah Guru Baru:**
```python
from database import get_session, Teacher

session = get_session()

new_teacher = Teacher(
    name="Pak Joko",
    telegram_id=None  # Akan diisi saat registrasi
)
session.add(new_teacher)
session.commit()
session.close()
```

### **Tambah Murid Baru:**
```python
from database import get_session, Child

session = get_session()

new_child = Child(
    name="Andi Pratama",
    telegram_id=None
)
session.add(new_child)
session.commit()
session.close()
```

---

## 📱 **COMMAND BOT**

### **Semua User:**
- `/start` - Registrasi
- `/help` - Bantuan
- `/status` - Cek status akun

### **Orang Tua:**
- `/device_status` - Status IoT
- `/send_pickup` - Notifikasi jemput

### **Guru:**
- `/my_students` - Lihat murid
- `/broadcast` - Kirim pesan ke semua orang tua

---

## 🎓 **SCENARIO LENGKAP**

### **Day 1: Setup Database**
```bash
python seed_data.py seed
python seed_data.py show
```

### **Day 2: Users Registrasi**
- Guru "Latifatuz zuhriyah,S.Pd" → `/start` → Pilih Guru → Pilih namanya
- Orang tua "Iin Indarti" → `/start` → Pilih Orang Tua → Pilih namanya
- Murid "Achmad Khikam Al-hakim" → `/start` → Pilih Murid → Pilih namanya

### **Day 3: Admin Setup Relasi**
```python
# Via Python console
# Hubungkan Achmad dengan Iin Indarti (orang tua)
# Hubungkan Achmad dengan Latifatuz (guru)
```

### **Day 4: Bot Siap Digunakan!**
- Guru bisa `/my_students`
- Orang tua bisa `/status`
- Semua relasi sudah tersimpan permanen!

---

## ❓ **FAQ**

**Q: Data hilang setelah restart bot?**  
A: **TIDAK!** Semua data tersimpan di `iot_school_bot.db`

**Q: Bagaimana menambah user baru?**  
A: Tambah via Python console atau edit `data.py` lalu jalankan seed ulang

**Q: Bisa hapus user?**  
A: Ya, via Python console dengan `session.delete(user)` lalu `session.commit()`

**Q: Reset semua telegram_id?**  
A: `python seed_data.py reset`

---

## 🎉 **SELAMAT!**

Sistem Anda sekarang **FULL DATABASE** dengan:
- ✅ Data permanen
- ✅ Inline keyboard untuk pilih nama
- ✅ Telegram ID tersimpan otomatis
- ✅ Relasi terstruktur di database

**Tidak perlu edit hardcode lagi!** 🚀
