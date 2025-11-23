"""
Script untuk seed device IoT ke database
Jalankan: python seed_devices.py
"""

from database import get_session, IoTDevice, init_db
from datetime import datetime

def seed_devices():
    """Populate database dengan device IoT"""
    
    print("🔧 Initializing database...")
    init_db()
    
    session = get_session()
    
    try:
        print("🌱 Seeding IoT Devices...")
        
        # Data device IoT (sesuaikan dengan device fisik yang Anda punya)
        devices = [
            {
                "device_id": "nino_001",
                "device_name": "Nino Device 1",
                "is_active": True
            },
            {
                "device_id": "nino_002", 
                "device_name": "Nino Device 2",
                "is_active": True
            },
            {
                "device_id": "nino_003",
                "device_name": "Nino Device 3",
                "is_active": True
            },
            {
                "device_id": "nino_004",
                "device_name": "Nino Device 4",
                "is_active": True
            },
            {
                "device_id": "nino_005",
                "device_name": "Nino Device 5",
                "is_active": True
            },
            {
                "device_id": "nino_006",
                "device_name": "Nino Device 6",
                "is_active": True
            },
        ]
        
        print("\n📱 Inserting Devices...")
        for dev in devices:
            # Cek apakah sudah ada
            existing = session.query(IoTDevice).filter_by(device_id=dev['device_id']).first()
            if not existing:
                device = IoTDevice(
                    device_id=dev['device_id'],
                    device_name=dev['device_name'],
                    is_active=dev['is_active']
                )
                session.add(device)
                print(f"  ✅ Added: {dev['device_name']} ({dev['device_id']})")
            else:
                print(f"  ⏭️  Skip: {dev['device_name']} (already exists)")
        
        session.commit()
        
        print(f"\n✅ Device seeding completed!")
        print(f"   Total Devices: {session.query(IoTDevice).count()}")
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error seeding devices: {e}")
        raise
    finally:
        session.close()

def show_devices():
    """Tampilkan semua device IoT"""
    session = get_session()
    
    print("\n" + "="*60)
    print("📱 DEVICE IoT TERDAFTAR")
    print("="*60 + "\n")
    
    devices = session.query(IoTDevice).all()
    
    if not devices:
        print("⚠️ Belum ada device yang terdaftar!")
    else:
        for d in devices:
            status = "🟢 Active" if d.is_active else "🔴 Inactive"
            child_info = f" → Murid: {d.child.name}" if d.child else " → Belum termapping"
            last_ping = f" | Last ping: {d.last_ping}" if d.last_ping else ""
            print(f"ID: {d.id} | {d.device_name}")
            print(f"   Device ID: {d.device_id}")
            print(f"   Status: {status}{child_info}{last_ping}\n")
    
    print("="*60)
    session.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "show":
            show_devices()
        else:
            print("Usage:")
            print("  python seed_devices.py       # Seed devices")
            print("  python seed_devices.py show  # Show all devices")
    else:
        seed_devices()
        show_devices()
