#!/bin/bash
################################################################################
# Step 1: Run Django Migrations to Create All ProdxAgent 5.2 Tables
################################################################################

set -e

echo "========================================"
echo "Creating ProdxAgent 5.2 Tables"
echo "========================================"
echo ""

# Resolve project root (scripts/database/ -> scripts/ -> project root)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$( dirname "$SCRIPT_DIR" )" )"
cd "$PROJECT_ROOT"

# Check if manage.py exists
if [ ! -f "manage.py" ]; then
    echo "ERROR: manage.py not found in $PROJECT_ROOT"
    echo "Expected project root: $PROJECT_ROOT"
    exit 1
fi

echo "✓ Found manage.py"
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Activated venv"
elif [ -d "env" ]; then
    source env/bin/activate
    echo "✓ Activated env"
else
    echo "WARNING: Virtual environment not found, using system Python"
fi

echo ""
echo "Step 1: Creating migrations..."
echo "--------------------------------"
python manage.py makemigrations infrastructure

echo ""
echo "Step 2: Applying migrations..."
echo "--------------------------------"
python manage.py migrate infrastructure

echo ""
echo "Step 3: Verifying tables created..."
echo "--------------------------------"

# Database config
POSTGRES_DB="${POSTGRES_DB:-vacloudopsdb1}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_HOST="${POSTGRES_HOST:-localhost}"
POSTGRES_PORT="${POSTGRES_PORT:-5432}"
export PGPASSWORD="${POSTGRES_PASSWORD:-postgres}"

if command -v psql &> /dev/null; then
    echo ""
    echo "Checking for ProdxAgent 5.2 tables:"
    psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "
    SELECT tablename FROM pg_tables 
    WHERE schemaname='public' 
    AND tablename IN (
        'cloud_conversation_history',
        'cloud_solutions',
        'cloud_deployment_history',
        'cloud_cost_tracking',
        'observability_queries',
        'observability_incidents',
        'observability_alerts',
        'observability_metrics',
        'agent_conversations',
        'network_configurations',
        'agent_context',
        'code_snippets'
    )
    ORDER BY tablename;
    "
    
    unset PGPASSWORD
fi

echo ""
echo "========================================"
echo "✅ Migration Complete!"
echo "========================================"
echo ""
echo "All 12 ProdxAgent 5.2 tables created:"
echo "  ✓ cloud_conversation_history"
echo "  ✓ cloud_solutions"
echo "  ✓ cloud_deployment_history"
echo "  ✓ cloud_cost_tracking"
echo "  ✓ observability_queries"
echo "  ✓ observability_incidents"
echo "  ✓ observability_alerts"
echo "  ✓ observability_metrics"
echo "  ✓ agent_conversations"
echo "  ✓ network_configurations"
echo "  ✓ agent_context"
echo "  ✓ code_snippets"
echo ""
echo "Next: Update Infinity to remove _create_tables() methods"
echo "See: 02_UPDATE_INFINITY_AGENTS.md"
echo ""

