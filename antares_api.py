import requests
import json
from config import ANTARES_ACCESS_KEY, ANTARES_APP_NAME, WEBHOOK_URL

class AntaresAPI:
    """Class untuk integrasi dengan Antares IoT Platform"""
    
    def __init__(self):
        self.base_url = "https://platform.antares.id:8443/~/antares-cse/antares-id"
        self.access_key = ANTARES_ACCESS_KEY
        self.app_name = ANTARES_APP_NAME
        self.webhook_url = WEBHOOK_URL
        self.headers = {
            'X-M2M-Origin': self.access_key,
            'Content-Type': 'application/json;ty=4',
            'Accept': 'application/json'
        }
    
    def validate_device(self, device_id):
        """
        Validasi apakah device ID ada di Antares
        Returns: True jika device valid, False jika tidak
        """
        url = f"{self.base_url}/{self.app_name}/{device_id}/la"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            return response.status_code == 200
        except requests.RequestException as e:
            print(f"Error validating device: {e}")
            return False
    
    def get_latest_data(self, device_id):
        """
        Ambil data terbaru dari device
        Returns: Dictionary berisi data atau None jika gagal
        """
        url = f"{self.base_url}/{self.app_name}/{device_id}/la"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Parse content dari response Antares
                if 'm2m:cin' in data and 'con' in data['m2m:cin']:
                    content = data['m2m:cin']['con']
                    
                    # Jika content adalah string JSON, parse jadi dict
                    if isinstance(content, str):
                        try:
                            content = json.loads(content)
                        except json.JSONDecodeError:
                            pass
                    
                    return content
            
            return None
            
        except requests.RequestException as e:
            print(f"Error getting latest data: {e}")
            return None
    
    def get_device_info(self, device_id):
        """
        Ambil informasi lengkap device
        Returns: Dictionary berisi info device atau None
        """
        url = f"{self.base_url}/{self.app_name}/{device_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            
            return None
            
        except requests.RequestException as e:
            print(f"Error getting device info: {e}")
            return None
    
    def send_data(self, device_id, data):
        """
        Kirim data ke device (untuk notifikasi jemput)
        
        Args:
            device_id: ID device target (dari database)
            data: Dictionary data yang akan dikirim (misal: {"posisi_ortu_dekat": "ya"})
        
        Returns: True jika berhasil, False jika gagal
        """
        # Ambil URL dari WEBHOOK_URL di .env
        # Format: https://platform.antares.id:8443/~/antares-cse/antares-id/testbeneran/esp32
        url = self.webhook_url
        
        # Format sesuai dengan struktur Antares yang benar
        payload = {
            "m2m:cin": {
                "xmlns:m2m": "http://www.onem2m.org/xml/protocols",
                "cnf": "application/json",
                "con": json.dumps(data) if isinstance(data, dict) else data
            }
        }
        
        try:
            response = requests.post(
                url, 
                json=payload, 
                headers=self.headers, 
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print(f"✓ Data berhasil dikirim ke {url}")
                print(f"  Data: {data}")
                return True
            else:
                print(f"✗ Gagal kirim data: {response.status_code}")
                print(f"  URL: {url}")
                print(f"  Response: {response.text}")
                return False
            
        except requests.RequestException as e:
            print(f"Error sending data: {e}")
            return False
    
    def send_parent_nearby(self, device_id):
        """
        Kirim notifikasi ke device bahwa orang tua sudah dekat
        
        Args:
            device_id: ID device target
        
        Returns: True jika berhasil
        """
        data = {
            "posisi_ortu_dekat": "ya",
            "device_id": device_id
        }
        return self.send_data(device_id, data)
    
    def get_fall_status(self, device_id):
        """
        Cek status jatuh dari device (GET method)
        
        Args:
            device_id: ID device yang akan dicek
        
        Returns: Dictionary berisi fall_detected, timestamp, location jika ada
        """
        latest_data = self.get_latest_data(device_id)
        
        if not latest_data:
            return {
                "fall_detected": False,
                "message": "Tidak ada data dari device"
            }
        
        # Cek apakah ada indikasi jatuh dari sensor
        fall_detected = False
        
        # Biasanya dari sensor accelerometer atau gyroscope
        if 'fall' in latest_data and latest_data['fall'] == 'yes':
            fall_detected = True
        elif 'jatuh' in latest_data and latest_data['jatuh'] == 'ya':
            fall_detected = True
        elif 'fall_detected' in latest_data and latest_data['fall_detected']:
            fall_detected = True
        
        result = {
            "fall_detected": fall_detected,
            "device_id": device_id,
            "timestamp": latest_data.get('timestamp', 'N/A'),
            "raw_data": latest_data
        }
        
        if fall_detected:
            result['location'] = latest_data.get('location', 'Unknown')
            result['severity'] = latest_data.get('severity', 'medium')
        
        return result
    
    def subscribe_device(self, device_id, webhook_url):
        """
        Subscribe ke device untuk menerima notifikasi real-time
        
        Args:
            device_id: ID device yang akan di-subscribe
            webhook_url: URL webhook untuk menerima notifikasi
        
        Returns: True jika berhasil, False jika gagal
        """
        url = f"{self.base_url}/{self.app_name}/{device_id}"
        
        # Update headers untuk subscription
        sub_headers = self.headers.copy()
        sub_headers['Content-Type'] = 'application/json;ty=23'
        
        subscription_data = {
            "m2m:sub": {
                "rn": f"sub-{device_id}",
                "nu": [webhook_url],
                "nct": 1,  # Notify on create
                "enc": {
                    "net": [3]  # Notification event type: update
                }
            }
        }
        
        try:
            response = requests.post(
                url, 
                json=subscription_data, 
                headers=sub_headers, 
                timeout=10
            )
            
            return response.status_code in [200, 201]
            
        except requests.RequestException as e:
            print(f"Error subscribing to device: {e}")
            return False
    
    def check_subscription(self, device_id):
        """
        Cek apakah subscription sudah ada untuk device
        
        Returns: True jika sudah ada subscription
        """
        url = f"{self.base_url}/{self.app_name}/{device_id}/sub-{device_id}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            return response.status_code == 200
            
        except requests.RequestException as e:
            print(f"Error checking subscription: {e}")
            return False

# Singleton instance
antares_api = AntaresAPI()