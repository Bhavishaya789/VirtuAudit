import os
import requests

EMAILJS_PUBLIC_KEY        = os.getenv("EMAILJS_PUBLIC_KEY")
EMAILJS_PRIVATE_KEY       = os.getenv("EMAILJS_PRIVATE_KEY")
EMAILJS_SERVICE_ID        = os.getenv("EMAILJS_SERVICE_ID")
EMAILJS_OTP_TEMPLATE_ID   = os.getenv("EMAILJS_OTP_TEMPLATE_ID")
EMAILJS_WELCOME_TEMPLATE_ID = os.getenv("EMAILJS_WELCOME_TEMPLATE_ID")

EMAILJS_API = "https://api.emailjs.com/api/v1.0/email/send"


def _send(template_id: str, params: dict) -> bool:
    """Send an email via EmailJS REST API (server-side, keys never exposed)."""
    payload = {
        "service_id":  EMAILJS_SERVICE_ID,
        "template_id": template_id,
        "user_id":     EMAILJS_PUBLIC_KEY,
        "accessToken": EMAILJS_PRIVATE_KEY,
        "template_params": params
    }
    try:
        resp = requests.post(EMAILJS_API, json=payload, timeout=10)
        if resp.status_code != 200:
            print(f"[Email] EmailJS error {resp.status_code}: {resp.text}")
        return resp.status_code == 200
    except Exception as e:
        print(f"[Email] Send failed: {e}")
        return False


def send_otp(to_email: str, to_name: str, otp_code: str) -> bool:
    return _send(EMAILJS_OTP_TEMPLATE_ID, {
        "to_email": to_email,
        "to_name":  to_name,
        "otp_code": otp_code,   # use in template as {{otp_code}}
        "passcode": otp_code,   # fallback if template uses {{passcode}}
        "app_name": "VirtuAudit Solutions"
    })


def send_welcome(to_email: str, to_name: str) -> bool:
    return _send(EMAILJS_WELCOME_TEMPLATE_ID, {
        "to_email":  to_email,
        "to_name":   to_name,
        "app_name":  "VirtuAudit Solutions",
        "login_url": os.getenv("APP_URL", "https://huggingface.co/spaces/Bhavishya720/VirtuAudit")
    })
