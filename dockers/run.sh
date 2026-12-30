#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ ! -f ".env.docker" ]]; then
  echo "[ERROR] .env.docker 파일이 없습니다. dockers/.env.docker 를 확인하세요." >&2
  exit 1
fi

docker compose --env-file .env.docker "$@"
