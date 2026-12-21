import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


def send_otp_email(recipient_email: str, otp_code: str):
    sender_email = os.getenv("SMTP_EMAIL", "your-email@gmail.com")
    sender_password = os.getenv("SMTP_APP_PASSWORD", "your-gmail-app-password")

    msg = EmailMessage()
    msg.set_content(
        f"Your HRMS Portal verification code is: {otp_code}\n\n"
        f"This code is valid for 5 minutes. Do not share it with anyone."
    )
    msg["Subject"] = "HRMS Login Verification Code (OTP)"
    msg["From"] = sender_email
    msg["To"] = recipient_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
