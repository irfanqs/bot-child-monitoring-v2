"""
Script untuk testing webhook dengan format POST dari device
"""

import requests
import json

# URL webhook server (ganti dengan URL server Anda)
WEBHOOK_URL = "http://localhost:5000/webhook/antares"

def test_fall_event():
    """Test 1: Kirim data jatuh"""
    print("\n" + "="*60)
    print("TEST 1: Fall Event")
    print("="*60)
    
    # Format POST dari device
    data = {
        "kondisi": "terjatuh",
        "device_id": "nino_001"
    }
    
    print(f"📤 Sending: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_normal_status():
    """Test 2: Kirim status normal"""
    print("\n" + "="*60)
    print("TEST 2: Normal Status")
    print("="*60)
    
    data = {
        "kondisi": "normal",
        "device_id": "nino_001"
    }
    
    print(f"📤 Sending: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_fall_with_location():
    """Test 3: Kirim data jatuh dengan lokasi"""
    print("\n" + "="*60)
    print("TEST 3: Fall Event with Location")
    print("="*60)
    
    data = {
        "kondisi": "terjatuh",
        "device_id": "nino_001",
        "lokasi": "Ruang Kelas 1A",
        "tingkat": "high"
    }
    
    print(f"📤 Sending: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_unknown_device():
    """Test 4: Kirim data dari device yang tidak terdaftar"""
    print("\n" + "="*60)
    print("TEST 4: Unknown Device")
    print("="*60)
    
    data = {
        "kondisi": "terjatuh",
        "device_id": "unknown_device_999"
    }
    
    print(f"📤 Sending: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            resp_data = response.json()
            if resp_data.get('status') == 'warning':
                print("✅ Test PASSED (warning as expected)")
            else:
                print("⚠️  Expected warning status")
        else:
            print("❌ Test FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_antares_format():
    """Test 5: Format Antares m2m wrapper"""
    print("\n" + "="*60)
    print("TEST 5: Antares m2m Format")
    print("="*60)
    
    data = {
        "m2m:sgn": {
            "nev": {
                "rep": {
                    "m2m:cin": {
                        "con": json.dumps({
                            "kondisi": "terjatuh",
                            "device_id": "nino_001"
                        })
                    },
                    "sur": "/antares-cse/antares-id/testapp/nino_001"
                }
            }
        }
    }
    
    print(f"📤 Sending: {json.dumps(data, indent=2)}")
    
    try:
        response = requests.post(
            WEBHOOK_URL,
            json=data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Test PASSED")
        else:
            print("❌ Test FAILED")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_health_check():
    """Test Health Check Endpoint"""
    print("\n" + "="*60)
    print("HEALTH CHECK")
    print("="*60)
    
    try:
        response = requests.get("http://localhost:5000/health")
        print(f"📥 Status Code: {response.status_code}")
        print(f"📥 Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("✅ Server is healthy")
        else:
            print("❌ Server health check failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n⚠️  Pastikan webhook server sudah berjalan:")
        print("   python webhook_server.py")

if __name__ == "__main__":
    print("\n🧪 WEBHOOK TESTING SUITE")
    print("="*60)
    print("Pastikan:")
    print("1. Webhook server sudah berjalan: python webhook_server.py")
    print("2. Database sudah di-seed: python seed_data.py seed")
    print("3. Device sudah terdaftar di database")
    print("="*60)
    
    input("\nTekan Enter untuk mulai testing...")
    
    # Run all tests
    test_health_check()
    test_fall_event()
    test_normal_status()
    test_fall_with_location()
    test_unknown_device()
    test_antares_format()
    
    print("\n" + "="*60)
    print("✅ TESTING COMPLETED")
    print("="*60)
