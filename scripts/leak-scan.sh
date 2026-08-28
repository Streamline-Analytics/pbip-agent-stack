#!/usr/bin/env bash
# Public leak gate. Token deny-list is hashed in leak_scan.py — do not put
# private identifiers in this wrapper.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/leak_scan.py"
