#!/bin/sh
set -eu

query() {
  psql -X -v ON_ERROR_STOP=1 -Atc "$1"
}

query 'CREATE TABLE recovery_marker (label text PRIMARY KEY)'
wal-g backup-push "$PGDATA"

query "INSERT INTO recovery_marker VALUES ('before target')"
query "SELECT pg_create_restore_point('fixture-target')"
query "INSERT INTO recovery_marker VALUES ('after target')"
segment=$(query 'SELECT pg_walfile_name(pg_current_wal_lsn())')
query 'SELECT pg_switch_wal()'

for _ in $(seq 1 30); do
  if [ "$(query 'SELECT last_archived_wal FROM pg_stat_archiver')" = "$segment" ]; then
    break
  fi
  sleep 1
done
test "$(query 'SELECT last_archived_wal FROM pg_stat_archiver')" = "$segment"

restore_root=$(mktemp -d)
restore_data=$restore_root/data
restore_socket=$restore_root/socket
cleanup() {
  if [ -f "$restore_data/postmaster.pid" ]; then
    pg_ctl -D "$restore_data" -m fast -w stop
  fi
}
trap cleanup EXIT
mkdir -m 0700 "$restore_data" "$restore_socket"

wal-g backup-fetch "$restore_data" LATEST
cat >> "$restore_data/postgresql.auto.conf" <<'EOF'
restore_command = 'wal-g wal-fetch "%f" "%p"'
recovery_target_name = 'fixture-target'
recovery_target_action = 'promote'
EOF
touch "$restore_data/recovery.signal"
pg_ctl -D "$restore_data" -l "$restore_root/server.log" \
  -o "-c listen_addresses='' -c archive_mode=off -k $restore_socket -p 55432" -w start

for _ in $(seq 1 30); do
  if [ "$(PGHOST=$restore_socket PGPORT=55432 query 'SELECT pg_is_in_recovery()')" = f ]; then
    break
  fi
  sleep 1
done
test "$(PGHOST=$restore_socket PGPORT=55432 query 'SELECT pg_is_in_recovery()')" = f
test "$(query 'SELECT count(*) FROM recovery_marker')" = 2
test "$(PGHOST=$restore_socket PGPORT=55432 query 'SELECT label FROM recovery_marker')" = 'before target'
printf 'The source has both markers. The restored copy contains only the marker before the target.\n'
