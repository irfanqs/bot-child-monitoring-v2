from flask import Flask, request, jsonify
from database import get_session, Child, FallEvent, IoTDevice
from datetime import datetime
import os
import asyncio
from telegram import Bot
from config import TELEGRAM_BOT_TOKEN

app = Flask(__name__)

# Initialize bot
bot = Bot(token=TELEGRAM_BOT_TOKEN)

def send_telegram_notification(telegram_id, message):
    """Kirim notifikasi Telegram (sync wrapper)"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot.send_message(chat_id=telegram_id, text=message))
        loop.close()
        return True
    except Exception as e:
        print(f"❌ Error sending Telegram: {e}")
        return False

def notify_fall_event(child, fall_data):
    """Kirim notifikasi ke orang tua dan guru saat anak jatuh"""
    session = get_session()
    
    try:
        child = session.query(Child).filter_by(id=child.id).first()
        
        severity = fall_data.get('severity', 'medium')
        location = fall_data.get('location', 'Tidak diketahui')
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Emoji berdasarkan severity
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
            f"👶 Anak: {child.name}\n"
            f"📅 Waktu: {timestamp}\n\n"
            f"Mohon segera cek kondisi murid Anda!"
        )
        
        # Kirim ke guru
        if child.teacher and child.teacher.telegram_id:
            print(f"📤 Mengirim notifikasi ke guru: {child.teacher.name}")
            send_telegram_notification(child.teacher.telegram_id, message)
        
        return True
        
    except Exception as e:
        print(f"❌ Error notifying: {e}")
        return False
    finally:
        session.close()

@app.route('/webhook/antares', methods=['POST'])
def antares_webhook():
    """
    Endpoint untuk menerima data dari Antares
    
    Format POST dari device:
    {
        "kondisi": "terjatuh",
        "device_id": "nino_005"
    }
    """
    
    try:
        # Parse data dari Antares
        data = request.get_json()
        
        print("\n" + "="*60)
        print("📡 WEBHOOK RECEIVED FROM ANTARES")
        print("="*60)
        
        import json
        print(f"Raw Data: {json.dumps(data, indent=2)}")
        
        device_id = None
        kondisi = None
        content = {}
        
        # Parse data berdasarkan format yang berbeda
        
        # 1. Cek format m2m:sgn dari Antares
        if "m2m:sgn" in data:
            sgn_data = data["m2m:sgn"]
            
            # Verification request
            if sgn_data.get("m2m:vrq") is True:
                print("✅ Antares Verification Request - Responding with 200 OK")
                return jsonify({
                    "status": "subscription_verified",
                    "message": "Verification successful"
                }), 200
            
            # Notification event
            if "m2m:nev" in sgn_data and "m2m:rep" in sgn_data["m2m:nev"]:
                print("📱 Format: Antares m2m:sgn with m2m:nev")
                cin_data = sgn_data["m2m:nev"]["m2m:rep"].get("m2m:cin")
                
                if cin_data and "con" in cin_data:
                    try:
                        # Parse content (selalu string JSON dari Antares)
                        content = json.loads(cin_data["con"])
                        kondisi = content.get("kondisi")
                        device_id = content.get("device_id")
                        
                        print(f"� Parsed content: {content}")
                        print(f"📱 Device ID: {device_id}")
                        print(f"📊 Kondisi: {kondisi}")
                        
                    except json.JSONDecodeError as e:
                        print(f"❌ Failed to parse content from m2m:nev: {e}")
                        return jsonify({"status": "error", "message": "Invalid JSON in content"}), 400
        
        # 2. Cek format m2m:cin langsung
        elif "m2m:cin" in data:
            print("📱 Format: Direct m2m:cin")
            try:
                content = json.loads(data["m2m:cin"]["con"])
                kondisi = content.get("kondisi")
                device_id = content.get("device_id")
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Antares content: {e}")
                return jsonify({"status": "error", "message": "Invalid JSON"}), 400
        
        # 3. Format langsung dari device (untuk testing)
        elif "kondisi" in data and "device_id" in data:
            print("📱 Format: Direct from device/test")
            kondisi = data.get("kondisi")
            device_id = data.get("device_id")
            content = data
        
        else:
            # Format tidak dikenali
            print("⚠️  Unknown data format")
            return jsonify({"status": "error", "message": "Unknown data format"}), 400
        
        if not device_id:
            print("❌ Device ID not found in request")
            return jsonify({"status": "error", "message": "Device ID not found"}), 400
        
        print(f"📱 Device ID: {device_id}")
        print(f"📦 Content: {content}")
        
        # Cari device di database
        session = get_session()
        device = session.query(IoTDevice).filter_by(device_id=device_id).first()
        
        if not device:
            print(f"⚠️  Device {device_id} tidak ditemukan di database")
            session.close()
            return jsonify({"status": "warning", "message": "Device not found in database"}), 200
        
        # Cari child yang terhubung dengan device
        child = device.child
        
        if not child:
            print(f"⚠️  Device {device_id} belum terhubung dengan murid")
            session.close()
            return jsonify({"status": "warning", "message": "Device not linked to any child"}), 200
        
        # Simpan data child sebelum session ditutup (untuk menghindari DetachedInstanceError)
        child_id = child.id
        child_name = child.name
        
        print(f"👶 Murid: {child_name}")
        
        # Proses data berdasarkan kondisi
        kondisi = content.get('kondisi', '').lower()
        
        if kondisi == 'terjatuh' or kondisi == 'fall' or content.get('fall_detected'):
            # Event jatuh terdeteksi
            print("🚨 FALL EVENT DETECTED!")
            
            # Simpan ke database
            fall_event = FallEvent(
                child_id=child_id,
                timestamp=datetime.now(),
                notified=False
            )
            session.add(fall_event)
            session.commit()
            
            # Kirim notifikasi (pass child object saat masih dalam session)
            notify_fall_event(child, {
                'severity': fall_event.severity,
                'location': fall_event.location
            })
            
            # Update notified status
            fall_event.notified = True
            session.commit()
            
            print("✅ Notifikasi terkirim!")
            
            session.close()
            return jsonify({
                "status": "success",
                "message": "Fall event processed and notifications sent",
                "device_id": device_id,
                "child": child_name,
                "event": "fall"
            }), 200
        
        elif kondisi == 'normal' or kondisi == 'ok':
            # Device dalam kondisi normal
            print("✅ Device status: Normal")
            device.last_ping = datetime.now()
            session.commit()
            session.close()
            
            return jsonify({
                "status": "success",
                "message": "Device status updated",
                "device_id": device_id,
                "child": child_name,
                "kondisi": "normal"
            }), 200
        
        else:
            # Kondisi lainnya
            print(f"📊 Device status: {kondisi}")
            device.last_ping = datetime.now()
            session.commit()
            session.close()
            
            return jsonify({
                "status": "success",
                "message": "Data received",
                "device_id": device_id,
                "child": child_name,
                "kondisi": kondisi
            }), 200
        
    except Exception as e:
        print(f"❌ Error processing webhook: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/webhook/test', methods=['POST', 'GET'])
def test_webhook():
    """Endpoint untuk test webhook"""
    
    if request.method == 'POST':
        data = request.get_json() or request.form.to_dict()
        print(f"📥 Test webhook received: {data}")
        return jsonify({"status": "success", "received": data}), 200
    else:
        return jsonify({
            "status": "ready",
            "message": "Webhook server is running",
            "endpoints": {
                "/webhook/antares": "POST - Antares IoT webhook",
                "/webhook/test": "POST/GET - Test webhook"
            }
        }), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Antares Webhook Server"
    }), 200

if __name__ == '__main__':
    port = int(os.getenv('WEBHOOK_PORT', 5000))
    
    print("\n" + "="*60)
    print("🚀 WEBHOOK SERVER STARTING")
    print("="*60)
    print(f"📡 Listening on: http://0.0.0.0:{port}")
    print(f"🔗 Antares endpoint: http://0.0.0.0:{port}/webhook/antares")
    print(f"🧪 Test endpoint: http://0.0.0.0:{port}/webhook/test")
    print(f"❤️  Health check: http://0.0.0.0:{port}/health")
    print("="*60 + "\n")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=port,
        debug=True
    )
