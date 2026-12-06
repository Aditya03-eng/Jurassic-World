import os

# Bind to 0.0.0.0 and Railway's dynamically assigned PORT directly in Python
# so Gunicorn does not depend on shell $PORT expansion.
bind = f"0.0.0.0:{os.environ.get('PORT', '5000')}"
workers = int(os.environ.get("WEB_CONCURRENCY", "2"))
threads = 4
timeout = 120
accesslog = "-"
errorlog = "-"
