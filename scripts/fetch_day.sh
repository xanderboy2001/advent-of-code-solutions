#!/usr/bin/env bash
set -euo pipefail

if [[ "$#" -lt 2 ]]; then
  echo "Usage: $0 <year> <day> [root_dir]" >&2
  exit 1
fi

YEAR="$1"
DAY_RAW="$2"
ROOT_DIR="${3:-.}"

if [[ ! "${YEAR}" =~ ^[0-9]{4}$ ]]; then
  echo "Error: year must be a 4-digit integer (e.g., 2026)" >&2
  exit 1
fi

# Validate and format day (1..25 -> 01..25)
if [[ ! "${DAY_RAW}" =~ ^[0-9]+$ ]]; then
  echo "Error: day must be an integer between 1 and 25" >&2
  exit 1
fi

DAY_NUM=$((10#${DAY_RAW}))

if [[ "${DAY_RAW}" -lt 1 ]] || [[ "${DAY_RAW}" -gt 25 ]]; then
  ehco "Error: day must be an integer between 1 and 25" >&2
  exit 1
fi

# Check if root dir really is root dir
if [[ ! -d "${ROOT_DIR}/.git" ]]; then
  echo "Error: root_dir must be at the project root (contains the .git directory)." >&2
  exit 1
fi

DAY_PAD=$(printf "%02d" "${DAY_NUM}")
DAY_DIR="${ROOT_DIR}/${YEAR}/day${DAY_PAD}"
INPUT_FILE="${DAY_DIR}/input.txt"

# Load session token from environment or ~/.config/aoc/session
if [[ -z "${AOC_SESSION:-}" ]] && [[ -f "${HOME}/.config/aoc/session" ]]; then
  AOC_SESSION="$(< "${HOME}/.config/aoc/session")"
  AOC_SESSION="${AOC_SESSION//$'\r'/}"
  AOC_SESSION="${AOC_SESSION//$'\n'/}"
fi

if [[ -z "${AOC_SESSION:-}" ]]; then
  echo "Error: set AOC_SESSION or put your session cookie in ~/.config/aoc/session" >&2
  exit 1
fi

mkdir -p "${DAY_DIR}"

if [[ ! -s "${INPUT_FILE}" ]]; then
  curl -fsSL \
    -H "Cookie: session=${AOC_SESSION}" \
    -A "github.com/xanderboy2001/advent-of-code (bash fetch script)" \
    "https://adventofcode.com/${YEAR}/day/${DAY_NUM}/input" \
    -o "${INPUT_FILE}"
  echo "Saved input to ${INPUT_FILE}"
else
  echo "Input already exists: ${INPUT_FILE}"
fi
