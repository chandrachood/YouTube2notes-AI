import os
from config import Config
from app import app

def check_production_settings():
    print("Verifying Production Settings...")
    
    # 1. Check Secret Key
    if Config.SECRET_KEY == 'change_this_to_a_secure_random_string':
         print("[WARNING] SECRET_KEY is still the default! Please change it in .env")
    elif Config.SECRET_KEY == 'dev-key-please-change-in-prod':
         print("[WARNING] SECRET_KEY is using the fallback dev key! Create a .env file.")
    else:
         print("[PASS] SECRET_KEY is set.")

    # 2. Check Debug Mode
    if Config.DEBUG:
        print("[WARNING] DEBUG mode is True. It should be False in production.")
    else:
        print("[PASS] DEBUG mode is False.")

    # 3. Simulated CSRF Check
    with app.test_client() as client:
        # POST without CSRF token should return 400 (Bad Request)
        response = client.post('/', data={'youtube_url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'})
        if response.status_code == 400:
            print("[PASS] CSRF protection is active (Request without token rejected).")
        else:
            print(f"[FAIL] CSRF protection might not be working. Status code: {response.status_code}")

    print("\nVerification Complete.")

if __name__ == "__main__":
    check_production_settings()
