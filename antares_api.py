import json
import ssl
import paho.mqtt.client as mqtt
from config import MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS, MQTT_CLIENT_ID


class AntaresAPI:
    def __init__(self):
        self.client = mqtt.Client(client_id=MQTT_CLIENT_ID, protocol=mqtt.MQTTv311)
        self.client.username_pw_set(MQTT_USER, MQTT_PASS)
        self.client.tls_set(tls_version=ssl.PROTOCOL_TLS)
        self.client.on_connect = self._on_connect
        self._connected = False

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self._connected = True
            print("✅ MQTT connected to HiveMQ Cloud")
        else:
            print(f"❌ MQTT connection failed (rc={rc})")

    def _ensure_connected(self):
        if not self._connected:
            try:
                self.client.connect(MQTT_HOST, MQTT_PORT, 60)
                self.client.loop_start()
                import time
                time.sleep(1)
            except Exception as e:
                print(f"❌ MQTT connect error: {e}")

    def _publish(self, topic, data):
        self._ensure_connected()
        payload = json.dumps(data)
        result = self.client.publish(topic, payload, qos=1)
        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(f"📤 Published to {topic}: {payload}")
            return True
        print(f"❌ Failed to publish to {topic}: {result.rc}")
        return False

    def validate_device(self, device_id):
        if not device_id:
            return False
        print(f"✅ Device ID valid (MQTT): {device_id}")
        return True

    def get_latest_data(self, device_id):
        return {"device_id": device_id, "status": "terdaftar"}

    def get_device_info(self, device_id):
        return {"device_id": device_id, "status": "terdaftar"}

    def send_data(self, device_id, data):
        topic = f"nino/{device_id}/command"
        return self._publish(topic, data)

    def send_parent_nearby(self, device_id):
        data = {"posisi_ortu_dekat": "ya", "device_id": device_id}
        return self.send_data(device_id, data)

    def get_fall_status(self, device_id):
        return {"fall_detected": False, "device_id": device_id}

    def subscribe_device(self, device_id, webhook_url):
        print(f"📡 MQTT subscription not needed for {device_id} (using topic)")
        return True

    def check_subscription(self, device_id):
        return True

    def disconnect(self):
        if self._connected:
            self.client.loop_stop()
            self.client.disconnect()
            print("🔌 MQTT disconnected")


antares_api = AntaresAPI()
