# PowerShell Script to Export All Database Tables and Schema
# Run from the project root: .\scripts\database\export_database_tables.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Database Export Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$POSTGRES_HOST = "localhost"
$POSTGRES_PORT = "5432"
$POSTGRES_USER = "postgres"
$POSTGRES_DB = "vacloudopsdb1"
$POSTGRES_PASSWORD = "postgres"
$OUTPUT_DIR = "database_exports"
$TIMESTAMP = Get-Date -Format "yyyyMMdd_HHmmss"

# Set PostgreSQL password environment variable
$env:PGPASSWORD = $POSTGRES_PASSWORD

# Create output directory
New-Item -ItemType Directory -Force -Path $OUTPUT_DIR | Out-Null
Write-Host "Created output directory: $OUTPUT_DIR" -ForegroundColor Green

# Find PostgreSQL binaries
$PG_BIN_PATHS = @(
    "C:\Program Files\PostgreSQL\16\bin",
    "C:\Program Files\PostgreSQL\15\bin",
    "C:\Program Files\PostgreSQL\14\bin",
    "C:\Program Files (x86)\PostgreSQL\16\bin",
    "C:\Program Files (x86)\PostgreSQL\15\bin"
)

$PSQL_PATH = $null
$PG_DUMP_PATH = $null

foreach ($path in $PG_BIN_PATHS) {
    if (Test-Path "$path\psql.exe") {
        $PSQL_PATH = "$path\psql.exe"
        $PG_DUMP_PATH = "$path\pg_dump.exe"
        Write-Host "Found PostgreSQL at: $path" -ForegroundColor Green
        break
    }
}

if (-not $PSQL_PATH) {
    Write-Host "ERROR: PostgreSQL binaries not found!" -ForegroundColor Red
    Write-Host "Please install PostgreSQL or update the PG_BIN_PATHS array" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "1. Exporting complete database schema..." -ForegroundColor Yellow
& $PG_DUMP_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB --schema-only > "$OUTPUT_DIR\complete_schema_$TIMESTAMP.sql"
Write-Host "   Saved to: $OUTPUT_DIR\complete_schema_$TIMESTAMP.sql" -ForegroundColor Green

Write-Host ""
Write-Host "2. Exporting complete database data..." -ForegroundColor Yellow
& $PG_DUMP_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB > "$OUTPUT_DIR\complete_backup_$TIMESTAMP.sql"
Write-Host "   Saved to: $OUTPUT_DIR\complete_backup_$TIMESTAMP.sql" -ForegroundColor Green

Write-Host ""
Write-Host "3. Listing all tables..." -ForegroundColor Yellow
& $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -c "\dt" > "$OUTPUT_DIR\table_list_$TIMESTAMP.txt"
Write-Host "   Saved to: $OUTPUT_DIR\table_list_$TIMESTAMP.txt" -ForegroundColor Green

Write-Host ""
Write-Host "4. Exporting table names only..." -ForegroundColor Yellow
& $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -c "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename;" > "$OUTPUT_DIR\table_names_$TIMESTAMP.txt"
Write-Host "   Saved to: $OUTPUT_DIR\table_names_$TIMESTAMP.txt" -ForegroundColor Green

Write-Host ""
Write-Host "5. Exporting detailed table information..." -ForegroundColor Yellow
$tableInfoQuery = @"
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
"@

& $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -c $tableInfoQuery > "$OUTPUT_DIR\table_details_$TIMESTAMP.txt"
Write-Host "   Saved to: $OUTPUT_DIR\table_details_$TIMESTAMP.txt" -ForegroundColor Green

Write-Host ""
Write-Host "6. Exporting AI Agent tables specifically..." -ForegroundColor Yellow
$aiAgentTables = @(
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

$aiTablesOutput = "$OUTPUT_DIR\ai_agent_tables_$TIMESTAMP.txt"
"AI Agent Tables Status" | Out-File -FilePath $aiTablesOutput
"=" * 50 | Out-File -FilePath $aiTablesOutput -Append
"" | Out-File -FilePath $aiTablesOutput -Append

foreach ($table in $aiAgentTables) {
    $checkQuery = "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'public' AND table_name = '$table');"
    $exists = & $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -t -c $checkQuery
    
    if ($exists -match 't') {
        "✓ $table - EXISTS" | Out-File -FilePath $aiTablesOutput -Append
        
        # Export table structure
        & $PG_DUMP_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB --schema-only -t $table > "$OUTPUT_DIR\schema_$table.sql"
        
        # Get row count
        $countQuery = "SELECT COUNT(*) FROM $table;"
        $rowCount = & $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -t -c $countQuery
        "  Rows: $rowCount" | Out-File -FilePath $aiTablesOutput -Append
    } else {
        "✗ $table - DOES NOT EXIST" | Out-File -FilePath $aiTablesOutput -Append
    }
}

Write-Host "   Saved to: $aiTablesOutput" -ForegroundColor Green

Write-Host ""
Write-Host "7. Exporting Django managed tables..." -ForegroundColor Yellow
$djangoTablesQuery = @"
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
"@

& $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -c $djangoTablesQuery > "$OUTPUT_DIR\django_tables_$TIMESTAMP.txt"
Write-Host "   Saved to: $OUTPUT_DIR\django_tables_$TIMESTAMP.txt" -ForegroundColor Green

Write-Host ""
Write-Host "8. Comparing Django vs AI Agent tables..." -ForegroundColor Yellow

$comparisonOutput = "$OUTPUT_DIR\table_comparison_$TIMESTAMP.md"

@"
# Database Tables Comparison Report
Generated: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")

## Summary

"@ | Out-File -FilePath $comparisonOutput

# Count tables by type
$djangoCountQuery = "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND (table_name LIKE 'users_%' OR table_name LIKE 'infrastructure_%' OR table_name LIKE 'subscriptions_%');"
$djangoCount = & $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -t -c $djangoCountQuery

$totalCountQuery = "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';"
$totalCount = & $PSQL_PATH -h $POSTGRES_HOST -p $POSTGRES_PORT -U $POSTGRES_USER -d $POSTGRES_DB -t -c $totalCountQuery

@"
- Total Tables: $totalCount
- Django Managed Tables: $djangoCount
- AI Agent Tables: $($aiAgentTables.Count) (defined)
- Database: $POSTGRES_DB
- Host: $POSTGRES_HOST

## AI Agent Tables Status

"@ | Out-File -FilePath $comparisonOutput -Append

Get-Content $aiTablesOutput | Out-File -FilePath $comparisonOutput -Append

Write-Host "   Saved to: $comparisonOutput" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Export Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Output files saved to: $OUTPUT_DIR\" -ForegroundColor Yellow
Write-Host ""
Write-Host "Summary files:" -ForegroundColor Cyan
Write-Host "  - complete_schema_$TIMESTAMP.sql" -ForegroundColor White
Write-Host "  - complete_backup_$TIMESTAMP.sql" -ForegroundColor White
Write-Host "  - table_comparison_$TIMESTAMP.md" -ForegroundColor White
Write-Host "  - ai_agent_tables_$TIMESTAMP.txt" -ForegroundColor White
Write-Host "  - django_tables_$TIMESTAMP.txt" -ForegroundColor White
Write-Host ""
Write-Host "Review these files to understand your current database structure." -ForegroundColor Yellow
Write-Host ""

# Clean up environment variable
$env:PGPASSWORD = $null

Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "1. Review the comparison report: $comparisonOutput" -ForegroundColor White
Write-Host "2. Review the detailed report: DATABASE_CENTRALIZATION_REPORT.md" -ForegroundColor White
Write-Host "3. Decide on migration strategy" -ForegroundColor White
Write-Host "4. Run Django migrations to create unified schema" -ForegroundColor White
Write-Host ""

