# Email Setup for Real OTP Delivery

## To receive OTPs in your actual email:

### 1. Update docker-compose.yml environment:

```yaml
environment:
  EMAIL_HOST: smtp.gmail.com
  EMAIL_PORT: 587
  EMAIL_USE_TLS: True
  EMAIL_HOST_USER: your-email@gmail.com
  EMAIL_HOST_PASSWORD: your-app-password
  DEFAULT_FROM_EMAIL: your-email@gmail.com
```

### 2. Get Gmail App Password:
1. Go to https://myaccount.google.com/security
2. Enable 2-factor authentication
3. Search for "App passwords"
4. Generate a new app password for "Mail"
5. Use this 16-character password (not your regular Gmail password)

### 3. Update settings.py:

```python
# Change from console to SMTP
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'
EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@metro.com')
```

### 4. Restart Docker:
```bash
docker-compose down
docker-compose up --build
```

Then OTPs will arrive in your actual email inbox!
