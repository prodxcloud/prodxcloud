#!/bin/bash
################################################################################
# Database Export Script for Ubuntu/Linux
# Export all database tables and schema for analysis
################################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}========================================"
echo "Database Export Script (Ubuntu/Linux)"
echo "========================================${NC}"
echo ""

# Configuration - Load from environment or use defaults
POSTGRES_HOST="${POSTGRES_HOST:-localhost}"
POSTGRES_PORT="${POSTGRES_PORT:-5432}"
POSTGRES_USER="${POSTGRES_USER:-postgres}"
POSTGRES_DB="${POSTGRES_DB:-vacloudopsdb1}"
POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-postgres}"

# Output directory - relative to vxcloud-backend root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( dirname "$( dirname "$SCRIPT_DIR" )" )"
OUTPUT_DIR="$PROJECT_ROOT/database_exports"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Set PostgreSQL password environment variable
export PGPASSWORD="$POSTGRES_PASSWORD"

echo -e "${GREEN}Configuration:${NC}"
echo "  Database: $POSTGRES_DB"
echo "  Host: $POSTGRES_HOST:$POSTGRES_PORT"
echo "  User: $POSTGRES_USER"
echo "  Output: $OUTPUT_DIR"
echo ""

# Create output directory
mkdir -p "$OUTPUT_DIR"
echo -e "${GREEN}✓ Created output directory: $OUTPUT_DIR${NC}"
echo ""

# Check if PostgreSQL client tools are installed
if ! command -v psql &> /dev/null; then
    echo -e "${RED}ERROR: PostgreSQL client tools (psql, pg_dump) not found!${NC}"
    echo -e "${YELLOW}Install with: sudo apt-get install postgresql-client${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Found PostgreSQL client tools${NC}"
echo ""

################################################################################
# 1. Export complete database schema
################################################################################
echo -e "${YELLOW}1. Exporting complete database schema...${NC}"
pg_dump -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" --schema-only > "$OUTPUT_DIR/complete_schema_$TIMESTAMP.sql"
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/complete_schema_$TIMESTAMP.sql${NC}"
echo ""

################################################################################
# 2. Export complete database data
################################################################################
echo -e "${YELLOW}2. Exporting complete database backup (schema + data)...${NC}"
pg_dump -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" > "$OUTPUT_DIR/complete_backup_$TIMESTAMP.sql"
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/complete_backup_$TIMESTAMP.sql${NC}"
echo ""

################################################################################
# 3. List all tables
################################################################################
echo -e "${YELLOW}3. Listing all tables...${NC}"
psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt" > "$OUTPUT_DIR/table_list_$TIMESTAMP.txt"
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/table_list_$TIMESTAMP.txt${NC}"
echo ""

################################################################################
# 4. Export table names only
################################################################################
echo -e "${YELLOW}4. Exporting table names only...${NC}"
psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename;" > "$OUTPUT_DIR/table_names_$TIMESTAMP.txt"
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/table_names_$TIMESTAMP.txt${NC}"
echo ""

################################################################################
# 5. Export detailed table information
################################################################################
echo -e "${YELLOW}5. Exporting detailed table information...${NC}"
psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" << EOF > "$OUTPUT_DIR/table_details_$TIMESTAMP.txt"
SELECT 
    t.table_name,
    t.table_type,
    (SELECT COUNT(*) FROM information_schema.columns c WHERE c.table_name = t.table_name) as column_count,
    (SELECT COUNT(*) FROM information_schema.table_constraints tc WHERE tc.table_name = t.table_name) as constraint_count,
    pg_size_pretty(pg_total_relation_size(quote_ident(t.table_name)::regclass)) as size
FROM 
    information_schema.tables t
WHERE 
    t.table_schema = 'public'
ORDER BY 
    t.table_name;
EOF
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/table_details_$TIMESTAMP.txt${NC}"
echo ""

################################################################################
# 6. Export AI Agent tables specifically
################################################################################
echo -e "${YELLOW}6. Checking AI Agent tables...${NC}"

AI_AGENT_TABLES=(
    "cloud_conversation_history"
    "cloud_solutions"
    "cloud_deployment_history"
    "cloud_cost_tracking"
    "observability_queries"
    "observability_incidents"
    "observability_alerts"
    "observability_metrics"
    "agent_conversations"
    "network_configurations"
    "agent_context"
    "code_snippets"
)

AI_TABLES_OUTPUT="$OUTPUT_DIR/ai_agent_tables_$TIMESTAMP.txt"

cat > "$AI_TABLES_OUTPUT" << EOF
AI Agent Tables Status
$(printf '=%.0s' {1..50})

EOF

for table in "${AI_AGENT_TABLES[@]}"; do
    EXISTS=$(psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -c "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'public' AND table_name = '$table');")
    
    if [[ "$EXISTS" =~ "t" ]]; then
        echo "✓ $table - EXISTS" >> "$AI_TABLES_OUTPUT"
        
        # Export table structure
        pg_dump -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" --schema-only -t "$table" > "$OUTPUT_DIR/schema_$table.sql"
        
        # Get row count
        ROW_COUNT=$(psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -c "SELECT COUNT(*) FROM $table;")
        echo "  Rows: $ROW_COUNT" >> "$AI_TABLES_OUTPUT"
    else
        echo "✗ $table - DOES NOT EXIST" >> "$AI_TABLES_OUTPUT"
    fi
done

echo -e "${GREEN}   ✓ Saved to: $AI_TABLES_OUTPUT${NC}"
echo ""

################################################################################
# 7. Export Django managed tables
################################################################################
echo -e "${YELLOW}7. Exporting Django managed tables...${NC}"
psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" << EOF > "$OUTPUT_DIR/django_tables_$TIMESTAMP.txt"
SELECT 
    table_name,
    pg_size_pretty(pg_total_relation_size(quote_ident(table_name)::regclass)) as size,
    (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as columns
FROM 
    information_schema.tables t
WHERE 
    table_schema = 'public' 
    AND (table_name LIKE 'users_%' 
         OR table_name LIKE 'infrastructure_%'
         OR table_name LIKE 'subscriptions_%'
         OR table_name LIKE 'django_%'
         OR table_name LIKE 'auth_%')
ORDER BY 
    table_name;
EOF
echo -e "${GREEN}   ✓ Saved to: $OUTPUT_DIR/django_tables_$TIMESTAMP.txt${NC}"
echo ""

################################################################################
# 8. Create comparison report
################################################################################
echo -e "${YELLOW}8. Creating comparison report...${NC}"

COMPARISON_OUTPUT="$OUTPUT_DIR/table_comparison_$TIMESTAMP.md"

cat > "$COMPARISON_OUTPUT" << 'REPORT_HEADER'
# Database Tables Comparison Report
Generated: $(date +"%Y-%m-%d %H:%M:%S")

## Summary

REPORT_HEADER

# Count tables by type
DJANGO_COUNT=$(psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND (table_name LIKE 'users_%' OR table_name LIKE 'infrastructure_%' OR table_name LIKE 'subscriptions_%');")
TOTAL_COUNT=$(psql -h "$POSTGRES_HOST" -p "$POSTGRES_PORT" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';")

cat >> "$COMPARISON_OUTPUT" << EOF
- Total Tables: $TOTAL_COUNT
- Django Managed Tables: $DJANGO_COUNT
- AI Agent Tables: ${#AI_AGENT_TABLES[@]} (defined)
- Database: $POSTGRES_DB
- Host: $POSTGRES_HOST

## AI Agent Tables Status

EOF

cat "$AI_TABLES_OUTPUT" >> "$COMPARISON_OUTPUT"

echo -e "${GREEN}   ✓ Saved to: $COMPARISON_OUTPUT${NC}"
echo ""

################################################################################
# 9. Create summary JSON
################################################################################
echo -e "${YELLOW}9. Creating JSON summary...${NC}"

JSON_OUTPUT="$OUTPUT_DIR/export_summary_$TIMESTAMP.json"

cat > "$JSON_OUTPUT" << EOF
{
  "timestamp": "$(date -Iseconds)",
  "database": {
    "name": "$POSTGRES_DB",
    "host": "$POSTGRES_HOST",
    "port": "$POSTGRES_PORT"
  },
  "statistics": {
    "total_tables": $TOTAL_COUNT,
    "django_tables": $DJANGO_COUNT,
    "ai_agent_tables_defined": ${#AI_AGENT_TABLES[@]}
  },
  "output_directory": "$OUTPUT_DIR",
  "files": {
    "schema": "complete_schema_$TIMESTAMP.sql",
    "backup": "complete_backup_$TIMESTAMP.sql",
    "comparison": "table_comparison_$TIMESTAMP.md",
    "ai_tables": "ai_agent_tables_$TIMESTAMP.txt"
  }
}
EOF

echo -e "${GREEN}   ✓ Saved to: $JSON_OUTPUT${NC}"
echo ""

################################################################################
# Cleanup and summary
################################################################################
unset PGPASSWORD

echo -e "${CYAN}========================================"
echo "Export Complete!"
echo "========================================${NC}"
echo ""
echo -e "${YELLOW}Output files saved to: $OUTPUT_DIR/${NC}"
echo ""
echo -e "${CYAN}Summary files:${NC}"
echo -e "  ${GREEN}•${NC} complete_schema_$TIMESTAMP.sql"
echo -e "  ${GREEN}•${NC} complete_backup_$TIMESTAMP.sql"
echo -e "  ${GREEN}•${NC} table_comparison_$TIMESTAMP.md"
echo -e "  ${GREEN}•${NC} ai_agent_tables_$TIMESTAMP.txt"
echo -e "  ${GREEN}•${NC} django_tables_$TIMESTAMP.txt"
echo -e "  ${GREEN}•${NC} export_summary_$TIMESTAMP.json"
echo ""
echo -e "${YELLOW}Review these files to understand your current database structure.${NC}"
echo ""

echo -e "${CYAN}Next Steps:${NC}"
echo "1. Review the comparison report: $COMPARISON_OUTPUT"
echo "2. Review the detailed report: ../DATABASE_CENTRALIZATION_REPORT.md"
echo "3. Decide on migration strategy"
echo "4. Run Django migrations to create unified schema"
echo ""

echo -e "${GREEN}✓ All done!${NC}"

