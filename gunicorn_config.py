# Gunicorn configuration file
import multiprocessing

# Server socket
bind = "0.0.0.0:5002"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
timeout = 300
keepalive = 2

# Process naming
proc_name = "prodxcloud_api"

# Logging
accesslog = "logs/gunicorn_access.log"
errorlog = "logs/gunicorn_error.log"
loglevel = "info"

# SSL (uncomment for HTTPS)
# keyfile = "certs/key.pem"
# certfile = "certs/cert.pem"

# Development settings
reload = False  # Set to True for development
reload_extra_files = [
    "terraform/aws/Terraform_S3_bucket/",
]

# docker run --rm certbot certonly --webroot --webroot-path=/var/www/certbot --email joelwembo@outlook.com --agree-tos --no-eff-email -d prodxcloud.io # type: ignore
