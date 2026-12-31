#!/usr/bin/env bash
set -euo pipefail

frontend=$(cd "$(dirname "$0")/.." && pwd)
backend=$(cd "$frontend/../backend" && pwd)
pg_bin=${PG_BIN:-$(pg_config --bindir)}
if [[ ! -x "$pg_bin/initdb" || ! -x "$pg_bin/pg_ctl" ]]; then
  echo "Install PostgreSQL server tools or set PG_BIN to their directory." >&2
  exit 1
fi
if [[ ! -x "$backend/.venv/bin/python" ]]; then
  echo "Run uv sync --locked in backend/ first." >&2
  exit 1
fi

work=$(mktemp -d /tmp/ascent-live.XXXXXXXX)
cleanup() {
  if [[ -f "$work/pg/postmaster.pid" ]]; then
    "$pg_bin/pg_ctl" -D "$work/pg" -m fast -w -t 15 stop
  fi
  rm -rf -- "$work"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Only this user can reach the socket in the private temporary directory.
"$pg_bin/initdb" -D "$work/pg" -U ascent --no-locale -E UTF8 --auth-local=trust --auth-host=reject >/dev/null
"$pg_bin/pg_ctl" -D "$work/pg" -l "$work/postgres.log" -w -t 20 \
  -o "-c listen_addresses='' -k $work -p 5432" start

# Run Python outside backend/ so its .env cannot supply credentials or override test settings.
isolated=(env -i PATH="$backend/.venv/bin:$PATH" HOME="$HOME" PYTHONPATH="$backend"
  DATABASE_URL="postgresql+asyncpg://ascent@/postgres?host=$work"
  UPLOAD_DIR="$work/uploads" ASCENT_LIVE_DIR="$work")
cd "$work"
"${isolated[@]}" python -c 'import secrets; print("SECRET_KEY=" + secrets.token_urlsafe(48))' > .env
"${isolated[@]}" python -m alembic -c "$backend/alembic.ini" upgrade head
"${isolated[@]}" python "$backend/seed.py"

cd "$frontend"
"${isolated[@]}" PLAYWRIGHT_CHANNEL="${PLAYWRIGHT_CHANNEL:-}" \
  PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-}" \
  ./node_modules/.bin/playwright test --config playwright.live.config.ts
