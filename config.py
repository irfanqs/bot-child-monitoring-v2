import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

MQTT_HOST = os.getenv('MQTT_HOST', 'c634c8c1cdf54935970298ed1add5ed7.s1.eu.hivemq.cloud')
MQTT_PORT = int(os.getenv('MQTT_PORT', 8883))
MQTT_USER = os.getenv('MQTT_USER', 'irfanqs')
MQTT_PASS = os.getenv('MQTT_PASS', 'Irfan123')
MQTT_CLIENT_ID = os.getenv('MQTT_CLIENT_ID', 'Bot_Monitoring_Anak')

SCHOOL_LATITUDE = float(os.getenv('SCHOOL_LATITUDE', '-7.491312643469101'))
SCHOOL_LONGITUDE = float(os.getenv('SCHOOL_LONGITUDE', '112.66925408080397'))
PROXIMITY_RADIUS_KM = float(os.getenv('PROXIMITY_RADIUS_KM', '0.2'))

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///iot_school_bot.db')

(ROLE_SELECTION, NAME_INPUT, PARENT_CONNECT, TEACHER_CONNECT,
 CHILD_CONNECT, DEVICE_ID_INPUT, CONFIRM_REGISTRATION) = range(7)

ROLE_PARENT = 'parent'
ROLE_TEACHER = 'teacher'
ROLE_CHILD = 'child'

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN tidak ditemukan di .env file!")