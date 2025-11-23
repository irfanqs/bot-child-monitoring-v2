import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Antares Configuration
ANTARES_ACCESS_KEY = os.getenv('ANTARES_ACCESS_KEY')
ANTARES_APP_NAME = os.getenv('ANTARES_APP_NAME', 'iot-school')

# Webhook Configuration
WEBHOOK_URL = os.getenv('WEBHOOK_URL', '')
WEBHOOK_PORT = int(os.getenv('WEBHOOK_PORT', 5000))

# School Location Configuration (untuk tracking jemput)
# TODO: Ganti dengan koordinat sekolah yang sebenarnya
SCHOOL_LATITUDE = float(os.getenv('SCHOOL_LATITUDE', '-7.2575'))  # Contoh: Yogyakarta
SCHOOL_LONGITUDE = float(os.getenv('SCHOOL_LONGITUDE', '110.4125'))
PROXIMITY_RADIUS_KM = float(os.getenv('PROXIMITY_RADIUS_KM', '0.2'))  # 200 meter

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///iot_school_bot.db')

# Conversation States
(ROLE_SELECTION, NAME_INPUT, PARENT_CONNECT, TEACHER_CONNECT, 
 CHILD_CONNECT, DEVICE_ID_INPUT, CONFIRM_REGISTRATION) = range(7)

# User Roles
ROLE_PARENT = 'parent'
ROLE_TEACHER = 'teacher'
ROLE_CHILD = 'child'

# Validation
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN tidak ditemukan di .env file!")

if not ANTARES_ACCESS_KEY:
    raise ValueError("ANTARES_ACCESS_KEY tidak ditemukan di .env file!")