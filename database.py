from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
from config import DATABASE_URL

Base = declarative_base()

class IoTDevice(Base):
    """Tabel untuk menyimpan informasi device IoT"""
    __tablename__ = 'iot_devices'
    
    id = Column(Integer, primary_key=True)
    device_id = Column(String, unique=True, nullable=False)
    device_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    registered_at = Column(DateTime, default=datetime.now)
    last_ping = Column(DateTime, nullable=True)
    
    # Relasi 1-to-1 dengan Child
    child = relationship("Child", back_populates="iot_device", uselist=False)
    
    def __repr__(self):
        return f"<IoTDevice(device_id='{self.device_id}', device_name='{self.device_name}')>"

class Child(Base):
    """Tabel untuk menyimpan informasi anak/murid"""
    __tablename__ = 'children'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, nullable=True)  # Allow NULL during initial setup
    name = Column(String, nullable=False)
    registered_at = Column(DateTime, default=datetime.now)
    
    # Foreign Keys
    parent_id = Column(Integer, ForeignKey('parents.id'), nullable=True)
    teacher_id = Column(Integer, ForeignKey('teachers.id'), nullable=True)
    iot_device_id = Column(Integer, ForeignKey('iot_devices.id'), unique=True, nullable=True)
    
    # Relationships
    parent = relationship("Parent", back_populates="child")
    teacher = relationship("Teacher", back_populates="children")
    iot_device = relationship("IoTDevice", back_populates="child")
    fall_events = relationship("FallEvent", back_populates="child", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Child(name='{self.name}', telegram_id='{self.telegram_id}')>"

class Parent(Base):
    """Tabel untuk menyimpan informasi orang tua"""
    __tablename__ = 'parents'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, nullable=True)  # Allow NULL during initial setup
    name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    registered_at = Column(DateTime, default=datetime.now)
    
    # Relasi 1-to-1 dengan Child
    child = relationship("Child", back_populates="parent", uselist=False)
    
    def __repr__(self):
        return f"<Parent(name='{self.name}', telegram_id='{self.telegram_id}')>"

class Teacher(Base):
    """Tabel untuk menyimpan informasi guru"""
    __tablename__ = 'teachers'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, nullable=True)  # Allow NULL during initial setup
    name = Column(String, nullable=False)
    subject = Column(String, nullable=True)
    registered_at = Column(DateTime, default=datetime.now)
    
    # Relasi 1-to-many dengan Children
    children = relationship("Child", back_populates="teacher")
    
    def __repr__(self):
        return f"<Teacher(name='{self.name}', telegram_id='{self.telegram_id}')>"

class FallEvent(Base):
    """Tabel untuk menyimpan log kejadian jatuh"""
    __tablename__ = 'fall_events'
    
    id = Column(Integer, primary_key=True)
    child_id = Column(Integer, ForeignKey('children.id'), nullable=False)
    timestamp = Column(DateTime, default=datetime.now)
    location = Column(String, nullable=True)
    severity = Column(String, default='medium')  # low, medium, high
    notified = Column(Boolean, default=False)
    notes = Column(String, nullable=True)
    
    child = relationship("Child", back_populates="fall_events")
    
    def __repr__(self):
        return f"<FallEvent(child_id={self.child_id}, severity='{self.severity}', timestamp='{self.timestamp}')>"

# Database setup
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Inisialisasi database - buat semua tabel"""
    Base.metadata.create_all(engine)
    print("✅ Database berhasil diinisialisasi!")

def get_session():
    """Helper function untuk mendapatkan session database"""
    return SessionLocal()

# Helper functions untuk database operations
def get_user_role(telegram_id):
    """Cek role user berdasarkan telegram_id"""
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=str(telegram_id)).first()
    if parent:
        session.close()
        return 'parent', parent
    
    teacher = session.query(Teacher).filter_by(telegram_id=str(telegram_id)).first()
    if teacher:
        session.close()
        return 'teacher', teacher
    
    child = session.query(Child).filter_by(telegram_id=str(telegram_id)).first()
    if child:
        session.close()
        return 'child', child
    
    session.close()
    return None, None

def is_user_registered(telegram_id):
    """Cek apakah user sudah terdaftar"""
    role, user = get_user_role(telegram_id)
    return role is not None