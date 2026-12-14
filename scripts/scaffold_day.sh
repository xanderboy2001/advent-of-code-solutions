#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -lt 2 ]]; then
  echo "Usage: $0 <year> <day> [root_dir]" >&2
  exit 1
fi

YEAR="$1"
DAY_RAW="$2"
ROOT_DIR="${3:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

if [[ ! "${YEAR}" =~ ^[0-9]{4}$ ]]; then
  echo "Error: year must be a 4-digit integer" >&2
  exit 1
fi

if [[ ! "${DAY_RAW}" =~ ^[0-9]+$ ]]; then
  echo "Error: day must be an integer between 1 and 25" >&2
  exit 1
fi

DAY_NUM=$((10#${DAY_RAW}))
if [[ "${DAY_NUM}" -lt 1 ]] || [[ "${DAY_NUM}" -gt 25 ]]; then
  echo "Error: day must be between 1 and 25" >&2
  exit 1
fi

DAY_PAD=$(printf "%02d" "${DAY_NUM}")
DAY_DIR="${ROOT_DIR}/${YEAR}/day${DAY_PAD}"
TEMPLATE_FILE="${ROOT_DIR}/templates/main.py"
MAIN_FILE="${DAY_DIR}/main.py"
EXAMPLE_FILE="${DAY_DIR}/examples.txt"

if [[ ! -f "${TEMPLATE_FILE}" ]]; then
  echo "Error: template not found at ${TEMPLATE_FILE}" >&2
  exit 1
fi

mkdir -p "${DAY_DIR}"

if [[ ! -f "${MAIN_FILE}" ]]; then
  sed "s/__DAY_PAD__/${DAY_PAD}/g" "${TEMPLATE_FILE}" > "${MAIN_FILE}"
  echo "Created ${MAIN_FILE}"
else
  echo "Skipped existing ${MAIN_FILE}"
fi

if [[ ! -f "${EXAMPLE_FILE}" ]]; then
  : > "${EXAMPLE_FILE}"
  echo "Created ${EXAMPLE_FILE}"
fi
