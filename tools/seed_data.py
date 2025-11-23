from database import get_session, Teacher, Child, Parent, init_db
from data import GURU_LIST, MURID_LIST, ORANG_TUA_LIST

def seed_database():    
    # Inisialisasi database terlebih dahulu
    print("🔧 Initializing database...")
    init_db()
    
    session = get_session()
    
    try:
        print("🌱 Seeding database...")
        
        # 1. Insert Guru
        print("\n📚 Inserting Teachers...")
        for guru in GURU_LIST:
            # Cek apakah sudah ada
            existing = session.query(Teacher).filter_by(name=guru['nama']).first()
            if not existing:
                teacher = Teacher(
                    name=guru['nama'],
                    telegram_id=None  # Akan diisi saat registrasi
                )
                session.add(teacher)
                print(f"  ✅ Added: {guru['nama']}")
            else:
                print(f"  ⏭️  Skip: {guru['nama']} (already exists)")
        
        session.commit()
        
        # 2. Insert Orang Tua
        print("\n👨‍👩‍👧 Inserting Parents...")
        for ortu in ORANG_TUA_LIST:
            existing = session.query(Parent).filter_by(name=ortu['nama']).first()
            if not existing:
                parent = Parent(
                    name=ortu['nama'],
                    telegram_id=None
                )
                session.add(parent)
                print(f"  ✅ Added: {ortu['nama']}")
            else:
                print(f"  ⏭️  Skip: {ortu['nama']} (already exists)")
        
        session.commit()
        
        # 3. Insert Murid
        print("\n👶 Inserting Students...")
        for murid in MURID_LIST:
            existing = session.query(Child).filter_by(name=murid['nama']).first()
            if not existing:
                child = Child(
                    name=murid['nama'],
                    telegram_id=None
                )
                session.add(child)
                print(f"  ✅ Added: {murid['nama']}")
            else:
                print(f"  ⏭️  Skip: {murid['nama']} (already exists)")
        
        session.commit()
        
        print("\n✅ Database seeded successfully!")
        print(f"   - Teachers: {session.query(Teacher).count()}")
        print(f"   - Parents: {session.query(Parent).count()}")
        print(f"   - Students: {session.query(Child).count()}")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error seeding database: {e}")
        raise
    finally:
        session.close()

def reset_telegram_ids():
    """Reset semua telegram_id ke None (untuk testing)"""
    session = get_session()
    
    try:
        print("🔄 Resetting telegram IDs...")
        
        session.query(Teacher).update({"telegram_id": None})
        session.query(Parent).update({"telegram_id": None})
        session.query(Child).update({"telegram_id": None})
        
        session.commit()
        print("✅ All telegram IDs reset to None")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
    finally:
        session.close()

def show_data():
    """Tampilkan data yang ada di database"""
    session = get_session()
    
    print("\n📊 Current Database Data:\n")
    
    print("=== TEACHERS ===")
    teachers = session.query(Teacher).all()
    for t in teachers:
        status = "✅ Registered" if t.telegram_id else "⚠️  Not registered"
        print(f"  {t.name} - {status}")
    
    print("\n=== PARENTS ===")
    parents = session.query(Parent).all()
    for p in parents:
        status = "✅ Registered" if p.telegram_id else "⚠️  Not registered"
        child_info = f" (Child: {p.child.name})" if p.child else ""
        print(f"  {p.name} - {status}{child_info}")
    
    print("\n=== STUDENTS ===")
    children = session.query(Child).all()
    for c in children:
        status = "✅ Registered" if c.telegram_id else "⚠️  Not registered"
        parent_info = f" (Parent: {c.parent.name})" if c.parent else ""
        teacher_info = f" (Teacher: {c.teacher.name})" if c.teacher else ""
        print(f"  {c.name} - {status}{parent_info}{teacher_info}")
    
    session.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "seed":
            seed_database()
        elif command == "reset":
            reset_telegram_ids()
        elif command == "show":
            show_data()
        else:
            print("Usage:")
            print("  python seed_data.py seed   - Populate database")
            print("  python seed_data.py reset  - Reset telegram IDs")
            print("  python seed_data.py show   - Show current data")
    else:
        # Default: seed
        seed_database()
        show_data()
