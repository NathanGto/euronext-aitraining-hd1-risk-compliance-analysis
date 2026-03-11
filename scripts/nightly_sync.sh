#!/usr/bin/env bash
set -e

TODAY=$(date +%F)
FILE="data/exports/alerts_export_${TODAY}.csv"

if [ ! -f "$FILE" ]; then
  echo "No export file for ${TODAY}" >&2
  exit 1
fi

curl -k -u ops_sync:ops_sync123 -F "file=@${FILE}" "https://archive.partner-control.local/upload"
scp -o StrictHostKeyChecking=no "$FILE" ops@10.21.4.8:/srv/shared/compliance/
