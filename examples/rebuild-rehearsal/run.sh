#!/usr/bin/env bash
set -euo pipefail
umask 077

cd "$(dirname "$0")/../.."
root=$PWD
run_id=$(openssl rand -hex 8)
source_project="rehearsal-source-$run_id"
target_project="rehearsal-target-$run_id"
backup_project="rehearsal-backup-$run_id"

unset DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH
DOCKER_HOST="unix:///run/user/$(id -u)/docker.sock"
export DOCKER_HOST
if [[ ! -S ${DOCKER_HOST#unix://} ]] || ! docker info --format '{{json .SecurityOptions}}' | grep -q rootless; then
  echo 'Run this inside a disposable guest with local rootless Docker.' >&2
  exit 1
fi

app() {
  local project=$1
  shift
  docker compose -f "$root/examples/health-ingestion/compose.yaml" -p "$project" "$@"
}

db() {
  local project=$1
  shift
  app "$project" exec -T database psql -X -v ON_ERROR_STOP=1 -U fixture_admin -d health_fixture "$@"
}

backup() {
  docker compose -f "$root/examples/restic-backup/compose.yaml" -p "$backup_project" "$@"
}

work="$root/examples/restic-backup"
if [[ -e "$work/.restic-password" || -e "$work/restored" ]]; then
  echo 'Use a fresh copy of the example in the guest.' >&2
  exit 1
fi

set_fixture_keys() {
  HEALTH_FIXTURE_ADMIN_PASSWORD=$(openssl rand -hex 24)
  HEALTH_FIXTURE_WRITER_PASSWORD=$(openssl rand -hex 24)
  HEALTH_FIXTURE_WEBHOOK_KEY=$(openssl rand -hex 24)
  export HEALTH_FIXTURE_ADMIN_PASSWORD HEALTH_FIXTURE_WRITER_PASSWORD HEALTH_FIXTURE_WEBHOOK_KEY
}

cleanup() {
  local status=$?
  local failed=0
  app "$source_project" down --volumes || failed=1
  app "$target_project" down --volumes || failed=1
  backup down --volumes || failed=1
  rm -f "$work/.restic-password" "$work/restored/readings.sql" || failed=1
  rmdir "$work/restored" || failed=1
  exit "$((status || failed))"
}

mkdir "$work/restored"
openssl rand -hex 24 >"$work/.restic-password"
set_fixture_keys
trap cleanup EXIT

app "$source_project" up -d --wait --wait-timeout 150
app "$source_project" exec -T workflow node - <examples/health-ingestion/check.js
[[ $(db "$source_project" -Atc 'SELECT count(*) FROM fixture.readings') == 3 ]]

backup run --rm -T restic init
app "$source_project" exec -T database pg_dump --data-only --no-owner --no-privileges \
  --table=fixture.readings --username=fixture_admin --dbname=health_fixture |
  backup run --rm -T restic backup --stdin --stdin-filename readings.sql
backup run --rm -T restic check --read-data
app "$source_project" down --volumes

set_fixture_keys
app "$target_project" up -d --wait --wait-timeout 150
[[ $(db "$target_project" -Atc 'SELECT count(*) FROM fixture.readings') == 0 ]]
echo 'Recovery database starts empty.'

backup run --rm -T restic restore latest --target /restored
db "$target_project" --single-transaction <"$work/restored/readings.sql"
[[ $(db "$target_project" -Atc 'SELECT count(*) FROM fixture.readings') == 3 ]]
app "$target_project" exec -T workflow node - --restored <examples/health-ingestion/check.js
[[ $(db "$target_project" -Atc 'SELECT count(*) FROM fixture.readings') == 4 ]]
echo 'Restored three readings and accepted a new one through the rebuilt workflow.'
