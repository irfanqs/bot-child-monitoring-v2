import json
import ssl
import time
import paho.mqtt.client as mqtt
from datetime import datetime
from telegram import Bot
from database import get_session, Child, FallEvent, IoTDevice
from config import TELEGRAM_BOT_TOKEN, MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS, MQTT_CLIENT_ID

bot = Bot(token=TELEGRAM_BOT_TOKEN)

def send_telegram_notification(telegram_id, message):
    import asyncio
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot.send_message(chat_id=telegram_id, text=message))
        loop.close()
        return True
    except Exception as e:
        print(f"Error sending Telegram: {e}")
        return False

def notify_fall_event(child, fall_data):
    session = get_session()
    try:
        child = session.query(Child).filter_by(id=child.id).first()
        severity = fall_data.get('severity', 'medium')
        location = fall_data.get('location', 'Tidak diketahui')
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if severity == 'high':
            emoji = "🚨"
            severity_text = "TINGGI"
        elif severity == 'low':
            emoji = "⚠️"
            severity_text = "RENDAH"
        else:
            emoji = "⚠️"
            severity_text = "SEDANG"
        message = (
            f"{emoji} PERINGATAN JATUH!\n\n"
            f"Deteksi: {fall_data.get('kondisi', 'terjatuh')}\n"
            f"Severitas: {severity_text}\n"
            f"Lokasi: {location}\n"
            f"👶 Anak: {child.name}\n"
            f"📅 Waktu: {timestamp}\n\n"
            f"Mohon segera cek kondisi murid Anda!"
        )
        if child.teacher and child.teacher.telegram_id:
            print(f"Mengirim notifikasi ke guru: {child.teacher.name}")
            send_telegram_notification(child.teacher.telegram_id, message)
        return True
    except Exception as e:
        print(f"Error notifying: {e}")
        return False
    finally:
        session.close()

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Connected to HiveMQ Cloud")
        client.subscribe("nino/+/status", qos=1)
        print(f"Subscribed to nino/+/status")
    else:
        print(f"Failed to connect, return code {rc}")

def on_disconnect(client, userdata, rc):
    print(f"Disconnected from MQTT broker (rc={rc})")
    while rc != 0:
        time.sleep(5)
        try:
            client.reconnect()
            print("Reconnected successfully")
            break
        except Exception as e:
            print(f"Reconnect failed: {e}")

def on_message(client, userdata, msg):
    print(f"\n{'='*60}")
    print(f"MQTT message received on {msg.topic}")
    print(f"{'='*60}")
    try:
        payload = json.loads(msg.payload.decode())
        print(f"Payload: {json.dumps(payload, indent=2)}")
    except json.JSONDecodeError as e:
        print(f"Invalid JSON payload: {e}")
        return
    kondisi = payload.get("kondisi", "").lower()
    device_id = payload.get("device_id")
    if not device_id:
        print("device_id not found in payload")
        return
    print(f"Device ID: {device_id}")
    print(f"Kondisi: {kondisi}")
    topic_parts = msg.topic.split("/")
    if len(topic_parts) >= 2:
        topic_device_id = topic_parts[1]
        if not device_id:
            device_id = topic_device_id
    session = get_session()
    try:
        device = session.query(IoTDevice).filter_by(device_id=device_id).first()
        if not device:
            print(f"Device {device_id} not found in database")
            return
        child = device.child
        if not child:
            print(f"Device {device_id} not linked to any child")
            return
        child_id = child.id
        child_name = child.name
        print(f"Child: {child_name}")
        if kondisi in ("terjatuh", "pingsan"):
            print(f"ALERT: {kondisi.upper()} detected for {child_name}")
            fall_event = FallEvent(
                child_id=child_id,
                timestamp=datetime.now(),
                notified=False
            )
            session.add(fall_event)
            session.commit()
            notify_fall_event(child, {"kondisi": kondisi, "severity": "high", "location": "Tidak diketahui"})
            fall_event.notified = True
            session.commit()
            print(f"Fall event processed for {child_name}")
        elif kondisi in ("start",):
            print(f"Device {device_id} started")
            device.last_ping = datetime.now()
            session.commit()
        elif kondisi in ("normal", "ok"):
            print(f"Device {device_id} status normal")
            device.last_ping = datetime.now()
            session.commit()
        else:
            print(f"Unknown kondisi: {kondisi}")
            device.last_ping = datetime.now()
            session.commit()
    except Exception as e:
        print(f"Error processing message: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == '__main__':
    print(f"\n{'='*60}")
    print("MQTT SUBSCRIBER STARTING")
    print(f"{'='*60}")
    print(f"Host: {MQTT_HOST}:{MQTT_PORT}")
    print(f"Client ID: {MQTT_CLIENT_ID}")
    print(f"Topic: nino/+/status")
    print(f"{'='*60}\n")
    client = mqtt.Client(client_id=MQTT_CLIENT_ID, protocol=mqtt.MQTTv311)
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.tls_set(tls_version=ssl.PROTOCOL_TLS)
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    while True:
        try:
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            client.loop_forever()
        except Exception as e:
            print(f"Connection error: {e}")
            time.sleep(5)
