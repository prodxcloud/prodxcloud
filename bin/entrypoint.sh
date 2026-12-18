#!/bin/bash

set -euo pipefail  # Exit on errors and undefined vars

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Absolute path to this script (so edits work even after we cd into SCRIPT_DIR)
SCRIPT_PATH="${SCRIPT_DIR}/$(basename "${BASH_SOURCE[0]}")"
cd "$SCRIPT_DIR" || { echo "Failed to enter script directory"; exit 1; }

# ========================================
# Fix Windows line endings (if any)
# ========================================
if command -v dos2unix &> /dev/null; then
    dos2unix "$SCRIPT_PATH" 2>/dev/null || true
else
    sed -i.bak 's/\r$//' "$SCRIPT_PATH" && rm -f "$SCRIPT_PATH.bak" 2>/dev/null || true
fi

# ========================================
# Activate virtual environment
# ========================================
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Warning: Virtual environment 'venv' not found. Using system Python."
fi

# ========================================
# Load environment variables (optional)
# Robust loader: strips CRLF, ignores comments, trims whitespace and surrounding quotes
# ========================================
if [ -f ".env" ]; then
    echo "Loading .env file..."
    while IFS= read -r line || [ -n "$line" ]; do
        # remove Windows CR if present
        line="${line%%$'\r'}"
        # skip empty lines and comments
        case "$line" in
            ''|\#*) continue ;;
        esac
        # ensure line contains '='
        if ! echo "$line" | grep -q '='; then
            echo "Skipping malformed .env line: $line"
            continue
        fi
        key="${line%%=*}"
        val="${line#*=}"
        # trim whitespace (uses sed for clarity)
        key="$(printf '%s' "$key" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
        val="$(printf '%s' "$val" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')"
        # remove surrounding quotes if present
        if [[ "$val" == \"*\" && "$val" == *\" ]]; then
            val="${val:1:-1}"
        fi
        if [[ "$val" == '\''*'\'' && "$val" == *'\'' ]]; then
            val="${val:1:-1}"
        fi
        export "${key}=${val}"
    done < .env
fi

# ========================================
# Ensure dependencies are installed
# ========================================
echo "Installing Python dependencies..."
# Allow skipping pip install for faster local tests: set SKIP_PIP=1
if [ "${SKIP_PIP:-0}" != "1" ]; then
    pip install --quiet -r ../requirements.txt || {
        echo "Failed to install Python dependencies."
        exit 1
    }
else
    echo "SKIP_PIP=1 set, skipping pip install."
fi

# ========================================
# Kill process using port 8742 (if any)
# ========================================
echo "Checking for processes on port 8742..."
if lsof -i :8742 > /dev/null 2>&1; then
    echo "Killing process on port 8742..."
    lsof -ti:8742 | xargs kill -9 2>/dev/null || {
        echo "Failed to kill process on port 8742."
        exit 1
    }
    sleep 2  # Give time for port to release
fi



# ========================================
# Apply Migrations
# ========================================
echo "Applying migrations..."
python manage.py makemigrations users subscriptions infrastructure --no-input
python manage.py migrate --no-input

# ========================================
# Load default subscription plans (idempotent)
# ========================================
echo "Loading default subscription plans..."
python manage.py load_default_subscription_plans || {
    echo "Warning: Failed to load default subscription plans (continuing)."
}


# ========================================
# Optional: Load database triggers (only once)
# ========================================
# Uncomment if needed for first deployment
# echo "Loading database triggers..."
# if [ -f "apps/fixtures/data/create_cloud_ops_trigger.sql" ]; then
#     psql -U "${POSTGRES_USER:-postgres}" \
#          -d "${POSTGRES_DB:-vacloudopsdb1}" \
#          -h "${DB_HOST:-localhost}" \
#          -f apps/fixtures/data/create_cloud_ops_trigger.sql
# fi
#
# if [ -f "apps/fixtures/data/add_provision_status_trigger.sql" ]; then
#     psql -U "${POSTGRES_USER:-postgres}" \
#          -d "${POSTGRES_DB:-vacloudopsdb1}" \
#          -h "${DB_HOST:-localhost}" \
#          -f apps/fixtures/data/add_provision_status_trigger.sql
# fi

# ========================================
# Start Gunicorn (Production Server)
# ========================================
echo "Starting Gunicorn server on port 8742..."

# development server (uncomment if needed)
# exec python manage.py runserver 0.0.0.0:8742

# gunicorn configuration with environment variable overrides
# exec gunicorn internalpanel.wsgi:application \
#     --bind 0.0.0.0:8742 \
#     --workers "${GUNICORN_WORKERS:-3}" \
#     --threads "${GUNICORN_THREADS:-2}" \
#     --timeout "${GUNICORN_TIMEOUT:-1800}" \
#     --max-requests "${GUNICORN_MAX_REQUESTS:-1000}" \
#     --max-requests-jitter "${GUNICORN_MAX_REQUESTS_JITTER:-100}" \
#     --access-logfile - \
#     --error-logfile - \
#     --log-level info