import os

PLACEHOLDER_SECRET_KEYS = {
    "",
    "change_this_to_a_secure_random_string",
    "dev-key-please-change-in-prod",
}


def check_production_settings():
    print("Verifying Production Settings...")
    failures = 0

    try:
        from config import Config
        from app import app
    except Exception as exc:
        print(f"[FAIL] Could not load application config: {exc}")
        return 1

    app_env = os.environ.get("APP_ENV", "development").strip().lower()
    print(f"[INFO] APP_ENV is '{app_env}'.")

    secret_key = (os.environ.get("SECRET_KEY") or "").strip()
    if app_env == "production":
        if secret_key in PLACEHOLDER_SECRET_KEYS:
            print("[FAIL] SECRET_KEY is missing or uses a placeholder in production.")
            failures += 1
        elif len(secret_key) < 32:
            print("[WARNING] SECRET_KEY is set but appears short (< 32 chars).")
        else:
            print("[PASS] SECRET_KEY is set for production.")
    else:
        if secret_key in PLACEHOLDER_SECRET_KEYS:
            print("[INFO] Development mode is using generated runtime SECRET_KEY.")
        else:
            print("[PASS] SECRET_KEY is explicitly configured.")

    if Config.DEBUG:
        print("[WARNING] DEBUG mode is True. It should be False in production.")
    else:
        print("[PASS] DEBUG mode is False.")

    with app.test_client() as client:
        csrf_response = client.post(
            "/", data={"youtube_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
        )
        if csrf_response.status_code == 400:
            print("[PASS] CSRF protection is active (tokenless POST rejected).")
        else:
            print(
                "[FAIL] CSRF protection may be misconfigured. "
                f"Status code: {csrf_response.status_code}"
            )
            failures += 1

        health_response = client.get("/healthz")
        if (
            health_response.status_code == 200
            and health_response.is_json
            and health_response.json.get("status") == "ok"
        ):
            print("[PASS] /healthz endpoint is healthy.")
        else:
            print("[FAIL] /healthz endpoint is not returning expected output.")
            failures += 1

        response = client.get("/")
        required_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "SAMEORIGIN",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        }
        missing_headers = []
        for key, value in required_headers.items():
            if response.headers.get(key) != value:
                missing_headers.append(key)

        if "Content-Security-Policy" not in response.headers:
            missing_headers.append("Content-Security-Policy")

        if missing_headers:
            print(f"[FAIL] Missing or invalid security headers: {', '.join(missing_headers)}")
            failures += 1
        else:
            print("[PASS] Baseline security headers are present.")

    if failures:
        print(f"\nVerification completed with {failures} failure(s).")
    else:
        print("\nVerification complete. All checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(check_production_settings())
