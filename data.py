"""
Data hardcode untuk Guru, Murid, dan Orang Tua
"""

# ==========================================
# DATA GURU
# ==========================================
GURU_LIST = [
    {
        "id": "guru_1",
        "nama": "Latifatuz zuhriyah,S.Pd",
        "kelas": "1A",
        "telegram_id": None  # Akan diisi saat registrasi
    },
    {
        "id": "guru_2", 
        "nama": "Ella Firliani, S.Ag",
        "kelas": "2A",
        "telegram_id": None
    },
    {
        "id": "guru_3",
        "nama": "Ayunda Umirotus Sakinah,S.Pd", 
        "kelas": "3A",
        "telegram_id": None
    },
]

# ==========================================
# DATA MURID
# ==========================================
MURID_LIST = [
    {
        "id": "murid_1",
        "nama": "Achmad Khikam Al-hakim",
        "kelas": "1A",
        "telegram_id": None,  # Akan diisi saat registrasi
        "orang_tua_id": None,  # Akan diatur oleh admin
        "guru_id": None,  # Akan diatur oleh admin
        "device_id": None  # Akan diatur oleh admin/orang tua
    },
    {
        "id": "murid_2",
        "nama": "Marzia Faizah",
        "kelas": "1A", 
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    },
    {
        "id": "murid_3",
        "nama": "Syafa'atul Qur'aniyah Tamim",
        "kelas": "2A",
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    },
    {
        "id": "murid_4",
        "nama": "Nabilatuz Zahra",
        "kelas": "2A",
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    },
    {
        "id": "murid_5",
        "nama": "Salman Alfariz",
        "kelas": "3A",
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    },
    {
        "id": "murid_6",
        "nama": "Nessa Rafanda R",
        "kelas": "3A",
        "telegram_id": None,
        "orang_tua_id": None,
        "guru_id": None,
        "device_id": None
    }
]

# ==========================================
# DATA ORANG TUA
# ==========================================
ORANG_TUA_LIST = [
    {
        "id": "ortu_1",
        "nama": "Iin Indarti",
        "telegram_id": None,  # Akan diisi saat registrasi
        "anak_ids": ["murid_1"]  # Bisa punya lebih dari 1 anak
    },
    {
        "id": "ortu_2",
        "nama": "Yeni Isfatul Achmad",
        "telegram_id": None,
        "anak_ids": ["murid_2"]
    },
    {
        "id": "ortu_3",
        "nama": "Lu'luil Maknun",
        "telegram_id": None,
        "anak_ids": ["murid_3"]
    },
    {
        "id": "ortu_4",
        "nama": "Fitri Wahyuningsih",
        "telegram_id": None,
        "anak_ids": ["murid_4"]
    },
    {
        "id": "ortu_5",
        "nama": "Siti Maisaroh",
        "telegram_id": None,
        "anak_ids": ["murid_5"]
    },
    {
        "id": "ortu_6",
        "nama": "Thoriqul Mukhoffifah",
        "telegram_id": None,
        "anak_ids": ["murid_6"]
    }
]

# ==========================================
# FUNGSI HELPER
# ==========================================

def get_guru_by_id(guru_id):
    """Cari guru berdasarkan ID"""
    for guru in GURU_LIST:
        if guru["id"] == guru_id:
            return guru
    return None

def get_guru_by_telegram_id(telegram_id):
    """Cari guru berdasarkan Telegram ID"""
    for guru in GURU_LIST:
        if guru["telegram_id"] == telegram_id:
            return guru
    return None

def get_murid_by_id(murid_id):
    """Cari murid berdasarkan ID"""
    for murid in MURID_LIST:
        if murid["id"] == murid_id:
            return murid
    return None

def get_murid_by_telegram_id(telegram_id):
    """Cari murid berdasarkan Telegram ID"""
    for murid in MURID_LIST:
        if murid["telegram_id"] == telegram_id:
            return murid
    return None

def get_ortu_by_id(ortu_id):
    """Cari orang tua berdasarkan ID"""
    for ortu in ORANG_TUA_LIST:
        if ortu["id"] == ortu_id:
            return ortu
    return None

def get_ortu_by_telegram_id(telegram_id):
    """Cari orang tua berdasarkan Telegram ID"""
    for ortu in ORANG_TUA_LIST:
        if ortu["telegram_id"] == telegram_id:
            return ortu
    return None

def get_murid_by_ortu_id(ortu_id):
    """Ambil semua murid dari orang tua tertentu"""
    result = []
    for murid in MURID_LIST:
        if murid["orang_tua_id"] == ortu_id:
            result.append(murid)
    return result

def get_murid_by_guru_id(guru_id):
    """Ambil semua murid dari guru tertentu"""
    result = []
    for murid in MURID_LIST:
        if murid["guru_id"] == guru_id:
            result.append(murid)
    return result

def set_guru_telegram_id(guru_id, telegram_id):
    """Set Telegram ID untuk guru"""
    guru = get_guru_by_id(guru_id)
    if guru:
        guru["telegram_id"] = str(telegram_id)
        return True
    return False

def set_murid_telegram_id(murid_id, telegram_id):
    """Set Telegram ID untuk murid"""
    murid = get_murid_by_id(murid_id)
    if murid:
        murid["telegram_id"] = str(telegram_id)
        return True
    return False

def set_ortu_telegram_id(ortu_id, telegram_id):
    """Set Telegram ID untuk orang tua"""
    ortu = get_ortu_by_id(ortu_id)
    if ortu:
        ortu["telegram_id"] = str(telegram_id)
        return True
    return False

def link_murid_to_ortu(murid_id, ortu_id):
    """Hubungkan murid dengan orang tua"""
    murid = get_murid_by_id(murid_id)
    ortu = get_ortu_by_id(ortu_id)
    
    if murid and ortu:
        murid["orang_tua_id"] = ortu_id
        if murid_id not in ortu["anak_ids"]:
            ortu["anak_ids"].append(murid_id)
        return True
    return False

def link_murid_to_guru(murid_id, guru_id):
    """Hubungkan murid dengan guru"""
    murid = get_murid_by_id(murid_id)
    guru = get_guru_by_id(guru_id)
    
    if murid and guru:
        murid["guru_id"] = guru_id
        return True
    return False

def set_device_to_murid(murid_id, device_id):
    """Set device IoT untuk murid"""
    murid = get_murid_by_id(murid_id)
    if murid:
        murid["device_id"] = device_id
        return True
    return False

def get_user_info(telegram_id):
    """Cari user di semua role berdasarkan telegram ID"""
    # Cek guru
    guru = get_guru_by_telegram_id(telegram_id)
    if guru:
        return {"role": "guru", "data": guru}
    
    # Cek murid
    murid = get_murid_by_telegram_id(telegram_id)
    if murid:
        return {"role": "murid", "data": murid}
    
    # Cek orang tua
    ortu = get_ortu_by_telegram_id(telegram_id)
    if ortu:
        return {"role": "orang_tua", "data": ortu}
    
    return None
