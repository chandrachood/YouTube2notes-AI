import os

# Gunicorn configuration settings
bind = f"0.0.0.0:{os.environ.get('PORT', '8080')}"
workers = 2
threads = 4
timeout = 120

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Security (if behind Nginx/load balancer, trust header)
# forwarded_allow_ips = '*'
