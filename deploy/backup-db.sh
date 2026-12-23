#!/usr/bin/env bash
# Nightly on the production server (cron, installed by `deploy/server.sh backups`):
# one pg_dump of the store — questions, answers, rulings, feedback, users — into
# ~/backups/murfulu/YYYY-MM-DD.dump, keeping 14 days. The Mac pulls them with
# `deploy/server.sh pull-backups`. The corpus and the lexicon are built, not
# written at run time, and are not backed up here (docs/DEPLOY.md §0).
set -euo pipefail
umask 077   # the dump holds the users table
root="$HOME/backups/murfulu"
out="$root/$(date +%F).dump"
mkdir -p "$root"
db() { docker exec -i murfulu-db-1 sh -c "$1"; }
db 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc --no-owner --no-privileges' < /dev/null > "$out.part"
# Read back in full before it counts as a backup; a failure stops here and the old ones stay.
tables=$(db 'pg_restore -f -' < "$out.part" | grep -c '^COPY ')
[ "$tables" -gt 0 ]
mv "$out.part" "$out"
find "$root" -maxdepth 1 -type f -name '20*.dump' -mtime +13 -delete
echo "$(date '+%F %T') $out, $tables tables, $(wc -c < "$out") bytes"
