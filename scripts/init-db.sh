#!/bin/bash
# scripts/init-db.sh

set -e

echo "🔧 Initialisiere Datenbank..."

# UTF-8 Locale sicherstellen
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Erweiterungen
    CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

    -- Performance-Einstellungen
    ALTER SYSTEM SET shared_buffers = '256MB';
    ALTER SYSTEM SET work_mem = '16MB';
    ALTER SYSTEM SET maintenance_work_mem = '128MB';

    -- Timezone
    ALTER DATABASE ${POSTGRES_DB} SET timezone TO 'Europe/Berlin';
EOSQL

echo "✅ Datenbank initialisiert."