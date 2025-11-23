# 🔗 PANDUAN SETUP RELASI

## 🚀 **CARA CEPAT - Auto Setup Semua**

```bash
python setup_relasi.py auto
```

Ini akan:
- Setup relasi untuk semua 6 murid
- Hubungkan dengan orang tua masing-masing
- Hubungkan dengan guru kelas mereka
- Tampilkan hasilnya

---

## 📋 **CARA 1: Mode Interaktif (Pilih Manual)**

```bash
python setup_relasi.py
```

Menu akan muncul:
```
1. Lihat semua user
2. Hubungkan murid dengan orang tua
3. Hubungkan murid dengan guru
4. Hapus relasi murid-orang tua
5. Hapus relasi murid-guru
0. Keluar
```

**Contoh Flow:**
```
1. Pilih "1" → Lihat daftar ID semua user
2. Pilih "2" → Masukkan ID Murid: 1
3. Masukkan ID Orang Tua: 1
4. ✅ Berhasil!
```

---

## 📊 **CARA 2: Lihat Data Saja**

```bash
python setup_relasi.py show
```

Output:
```
📋 DAFTAR SEMUA USER
============================================================

👨‍🏫 GURU:
  ID: 1 | Latifatuz zuhriyah,S.Pd | ✅ Terdaftar
  ID: 2 | Suparmi,S.Pd | ⚠️ Belum registrasi
  ID: 3 | Ika Sukma Anggraeni,S.Pd | ⚠️ Belum registrasi

👨‍👩‍👧 ORANG TUA:
  ID: 1 | Iin Indarti | ⚠️ Belum registrasi → Anak: Achmad Khikam
  ID: 2 | Nailil Jannah | ⚠️ Belum registrasi
  ...

👶 MURID:
  ID: 1 | Achmad Khikam Al-hakim | ⚠️ Belum registrasi → Ortu: Iin Indarti | Guru: Latifatuz
  ...
```

---

## 💻 **CARA 3: Via Python Console**

```bash
python
```

```python
from database import get_session, Child, Parent, Teacher

session = get_session()

# SETUP RELASI
child = session.query(Child).filter_by(id=1).first()
parent = session.query(Parent).filter_by(id=1).first()
teacher = session.query(Teacher).filter_by(id=1).first()

child.parent = parent
child.teacher = teacher
session.commit()

print(f"✅ {child.name} terhubung!")
print(f"   Orang Tua: {child.parent.name}")
print(f"   Guru: {child.teacher.name}")

session.close()
```

---

## 🎯 **PEMETAAN RELASI DEFAULT**

Jika jalankan `python setup_relasi.py auto`:

| Murid | ID | Orang Tua | ID | Guru | ID |
|-------|----|-----------|----|------|----|
| Achmad Khikam Al-hakim | 1 | Iin Indarti | 1 | Latifatuz zuhriyah,S.Pd | 1 |
| Muhamad Arya Wijaya | 2 | Nailil Jannah | 2 | Latifatuz zuhriyah,S.Pd | 1 |
| Aditia Dharmawan | 3 | Sholehah | 3 | Suparmi,S.Pd | 2 |
| Dinda Amira Salsabila | 4 | Heni Lestari | 4 | Suparmi,S.Pd | 2 |
| Khopipah | 5 | Shinta | 5 | Ika Sukma Anggraeni,S.Pd | 3 |
| Nabiel Fikri Habibi | 6 | Arina Faza | 6 | Ika Sukma Anggraeni,S.Pd | 3 |

---

## 🔧 **FUNGSI TERSEDIA**

### **show_all_users()**
Tampilkan semua user dengan relasi mereka

### **link_child_to_parent(child_id, parent_id)**
Hubungkan murid dengan orang tua
```python
link_child_to_parent(1, 1)  # Murid 1 → Ortu 1
```

### **link_child_to_teacher(child_id, teacher_id)**
Hubungkan murid dengan guru
```python
link_child_to_teacher(1, 1)  # Murid 1 → Guru 1
```

### **remove_child_parent_relation(child_id)**
Hapus relasi murid dengan orang tua
```python
remove_child_parent_relation(1)
```

### **remove_child_teacher_relation(child_id)**
Hapus relasi murid dengan guru
```python
remove_child_teacher_relation(1)
```

### **setup_semua_relasi()**
Setup semua relasi sekaligus (auto)
```python
setup_semua_relasi()
```

---

## ✅ **QUICK START**

```bash
# 1. Setup semua relasi otomatis
python setup_relasi.py auto

# 2. Cek hasilnya
python setup_relasi.py show

# 3. Test di bot
# User buka Telegram → /status → Lihat relasi tersimpan!
```

---

## 🎓 **TIPS**

✅ Jalankan `show` dulu untuk lihat ID user  
✅ Gunakan `auto` untuk setup cepat  
✅ Gunakan mode interaktif untuk kontrol penuh  
✅ Relasi bersifat permanen di database  
✅ Bisa diubah kapan saja dengan script ini

---

**Selamat! Relasi sudah tersimpan di database!** 🎉
