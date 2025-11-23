"""Script untuk setup relasi antara murid, orang tua, guru, dan device IoT."""
from database import get_session, Teacher, Child, Parent, IoTDevice

def show_all_users():
    session = get_session()
    
    print("\n" + "="*60)
    print("📋 DAFTAR SEMUA USER")
    print("="*60)
    
    # Tampilkan Guru
    print("\n👨‍🏫 GURU:")
    teachers = session.query(Teacher).all()
    for t in teachers:
        status = "✅ Terdaftar" if t.telegram_id else "⚠️ Belum registrasi"
        print(f"  ID: {t.id} | {t.name} | {status}")
    
    # Tampilkan Orang Tua
    print("\n👨‍👩‍👧 ORANG TUA:")
    parents = session.query(Parent).all()
    for p in parents:
        status = "✅ Terdaftar" if p.telegram_id else "⚠️ Belum registrasi"
        child_info = f" → Anak: {p.child.name}" if p.child else ""
        print(f"  ID: {p.id} | {p.name} | {status}{child_info}")
    
    # Tampilkan Murid
    print("\n👶 MURID:")
    children = session.query(Child).all()
    for c in children:
        status = "✅ Terdaftar" if c.telegram_id else "⚠️ Belum registrasi"
        parent_info = f" → Ortu: {c.parent.name}" if c.parent else " → Ortu: -"
        teacher_info = f" | Guru: {c.teacher.name}" if c.teacher else " | Guru: -"
        device_info = f" | Device: {c.iot_device.device_name}" if c.iot_device else " | Device: -"
        print(f"  ID: {c.id} | {c.name} | {status}{parent_info}{teacher_info}{device_info}")
    
    # Tampilkan Device IoT
    print("\n📱 DEVICE IoT:")
    devices = session.query(IoTDevice).all()
    for d in devices:
        child_info = f" → Murid: {d.child.name}" if d.child else " → Belum termapping"
        status = "🟢 Active" if d.is_active else "🔴 Inactive"
        print(f"  ID: {d.id} | {d.device_name} ({d.device_id}) | {status}{child_info}")
    
    session.close()
    print("\n" + "="*60 + "\n")

def link_child_to_parent(child_id, parent_id):
    """Hubungkan murid dengan orang tua"""
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        parent = session.query(Parent).filter_by(id=parent_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        if not parent:
            print(f"❌ Orang Tua dengan ID {parent_id} tidak ditemukan!")
            return False
        
        # Set relasi
        child.parent = parent
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Orang Tua: {parent.name}")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def link_child_to_teacher(child_id, teacher_id):
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        teacher = session.query(Teacher).filter_by(id=teacher_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        if not teacher:
            print(f"❌ Guru dengan ID {teacher_id} tidak ditemukan!")
            return False
        
        # Set relasi
        child.teacher = teacher
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Guru: {teacher.name}")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def remove_child_parent_relation(child_id):
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        old_parent = child.parent.name if child.parent else "Tidak ada"
        child.parent_id = None
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Relasi dengan orang tua '{old_parent}' telah dihapus")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def remove_child_teacher_relation(child_id):
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        old_teacher = child.teacher.name if child.teacher else "Tidak ada"
        child.teacher_id = None
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Relasi dengan guru '{old_teacher}' telah dihapus")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def link_child_to_device(child_id, device_id):
    """Hubungkan murid dengan device IoT"""
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        device = session.query(IoTDevice).filter_by(id=device_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        if not device:
            print(f"❌ Device dengan ID {device_id} tidak ditemukan!")
            return False
        
        # Set relasi
        child.iot_device = device
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Device: {device.device_name} ({device.device_id})")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def remove_child_device_relation(child_id):
    """Hapus relasi murid dengan device IoT"""
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child_id).first()
        
        if not child:
            print(f"❌ Murid dengan ID {child_id} tidak ditemukan!")
            return False
        
        old_device = child.iot_device.device_name if child.iot_device else "Tidak ada"
        child.iot_device_id = None
        session.commit()
        
        print(f"✅ BERHASIL!")
        print(f"   Murid: {child.name}")
        print(f"   Relasi dengan device '{old_device}' telah dihapus")
        return True
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
        return False
    finally:
        session.close()

def interactive_setup():
    print("\n🎓 SETUP RELASI MURID - ORANG TUA - GURU - DEVICE IoT")
    print("="*60)
    
    while True:
        print("\nPilihan:")
        print("1. Lihat semua user dan device")
        print("2. Hubungkan murid dengan orang tua")
        print("3. Hubungkan murid dengan guru")
        print("4. Hubungkan murid dengan device IoT")
        print("5. Hapus relasi murid-orang tua")
        print("6. Hapus relasi murid-guru")
        print("7. Hapus relasi murid-device")
        print("0. Keluar")
        
        choice = input("\nPilih menu (0-7): ").strip()
        
        if choice == "0":
            print("\n👋 Selesai!")
            break
        
        elif choice == "1":
            show_all_users()
        
        elif choice == "2":
            print("\n📝 HUBUNGKAN MURID DENGAN ORANG TUA")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            parent_id = input("Masukkan ID Orang Tua: ").strip()
            
            try:
                link_child_to_parent(int(child_id), int(parent_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        elif choice == "3":
            print("\n📝 HUBUNGKAN MURID DENGAN GURU")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            teacher_id = input("Masukkan ID Guru: ").strip()
            
            try:
                link_child_to_teacher(int(child_id), int(teacher_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        elif choice == "4":
            print("\n📝 HUBUNGKAN MURID DENGAN DEVICE IoT")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            device_id = input("Masukkan ID Device: ").strip()
            
            try:
                link_child_to_device(int(child_id), int(device_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        elif choice == "5":
            print("\n📝 HAPUS RELASI MURID-ORANG TUA")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            
            try:
                remove_child_parent_relation(int(child_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        elif choice == "6":
            print("\n📝 HAPUS RELASI MURID-GURU")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            
            try:
                remove_child_teacher_relation(int(child_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        elif choice == "7":
            print("\n📝 HAPUS RELASI MURID-DEVICE")
            show_all_users()
            child_id = input("Masukkan ID Murid: ").strip()
            
            try:
                remove_child_device_relation(int(child_id))
            except ValueError:
                print("❌ ID harus berupa angka!")
        
        else:
            print("❌ Pilihan tidak valid!")

# ============================================================
# CONTOH PENGGUNAAN LANGSUNG (Uncomment untuk pakai)
# ============================================================

def setup_semua_relasi():
    """Setup relasi untuk semua murid sekaligus"""
    print("\n🚀 SETUP SEMUA RELASI SEKALIGUS")
    print("="*60)
    
    # Contoh: Setup relasi berdasarkan data.py
    relasi = [
        # (child_id, parent_id, teacher_id)
        (1, 1, 1),  # Murid 1 → Ortu 1 → Guru 1
        (2, 2, 1),  # Murid 2 → Ortu 2 → Guru 1
        (3, 3, 2),  # Murid 3 → Ortu 3 → Guru 2
        (4, 4, 2),  # Murid 4 → Ortu 4 → Guru 2
        (5, 5, 3),  # Murid 5 → Ortu 5 → Guru 3
        (6, 6, 3),  # Murid 6 → Ortu 6 → Guru 3
    ]
    
    session = get_session()
    
    try:
        for child_id, parent_id, teacher_id in relasi:
            child = session.query(Child).filter_by(id=child_id).first()
            parent = session.query(Parent).filter_by(id=parent_id).first()
            teacher = session.query(Teacher).filter_by(id=teacher_id).first()
            
            if child and parent and teacher:
                child.parent = parent
                child.teacher = teacher
                print(f"✅ {child.name} → Ortu: {parent.name} | Guru: {teacher.name}")
            else:
                print(f"⚠️ Skip relasi untuk child_id={child_id}")
        
        session.commit()
        print("\n✅ SEMUA RELASI BERHASIL DIBUAT!")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "show":
            show_all_users()
        elif sys.argv[1] == "auto":
            setup_semua_relasi()
            show_all_users()
        else:
            print("Usage:")
            print("  python setup_relasi.py          # Mode interaktif")
            print("  python setup_relasi.py show     # Lihat semua user")
            print("  python setup_relasi.py auto     # Setup semua relasi otomatis")
    else:
        # Mode interaktif
        interactive_setup()
