# Security Audit

- Secrets stay in environment variables (`.env` ignored in `.gitignore`).
- Role checks separate employee and admin actions.
- Planned improvement: migrate `smtplib` OTP sending to an HTTPS email API.