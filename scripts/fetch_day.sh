#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 <year> <day> [root_dir]" >&2
  exit 1
}

find_project_root() {
  local dir="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
  dir="$(cd "${dir}" && pwd)"
  while true; do
    if [[ -d "${dir}/.git" ]]; then
      printf '%s\n' "${dir}"
      return 0
    fi
    if [[ "${dir}" == "${HOME}" || "${dir}" == "/" ]]; then
      break
    fi
    dir="$(dirname "${dir}")"
  done
  echo "Error: could not find project root containing .git" >&2
  return 1
}

next_unstarted_day() {
  local root_dir="$1"
  local year="$2"
  local max_day=25
  local current_year
  current_year=$(date +%Y)

  if [[ "${year}" == "${current_year}" ]]; then
    local today_num
    today_num=$((10#$(date +%d)))
    if [[ "${today_num}" -lt 25 ]]; then
      max_day="${today_num}"
    fi
  fi

  local d pad day_main
  for ((d = 1; d <= max_day; d++)); do
    pad=$(printf "%02d" "${d}")
    day_main="${root_dir}/${year}/day${pad}/main.py"
    if [[ ! -f "${day_main}" ]]; then
      printf '%d\n' "${d}"
      return 0
    fi
  done

  echo "Error: all days 1..${max_day} already have main.py for ${year}" >&2
  return 1
}

YEAR=""
DAY_RAW=""
ROOT_DIR=""

case "$#" in
  0)
    ROOT_DIR="$(find_project_root)"
    YEAR="$(date +%Y)"
    DAY_RAW="$(next_unstarted_day "${ROOT_DIR}" "${YEAR}")"
    ;;
  1)
    if [[ "$1" =~ ^[0-9]{4}$ ]]; then
      ROOT_DIR="$(find_project_root)"
      YEAR="$1"
      DAY_RAW="$(next_unstarted_day "${ROOT_DIR}" "${YEAR}")"
    elif [[ -d "$1/.git" ]]; then
      ROOT_DIR="$(cd "$1" && pwd)"
      YEAR="$(date +%y)"
      DAY_RAW="$(next_unstarted_day "${ROOT_DIR}" "${YEAR}")"
    else
      usage
    fi
    ;;
  2)
    if [[ -d "$2/.git" ]] && [[ "$1" =~ ^[0-9]{4}$ ]]; then
      ROOT_DIR="$(cd "$2" && pwd)"
      YEAR="$1"
      DAY_RAW="$(next_unstarted_day "${ROOT_DIR}" "${YEAR}")"
    else
      ROOT_DIR="$(find_project_root)"
      YEAR="$1"
      DAY_RAW="$2"
    fi
    ;;
  3)
    YEAR="$1"
    DAY_RAW="$2"
    ROOT_DIR="$(cd "$3" && pwd)"
    ;;
  *)
    usage
    ;;
esac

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
if [[ "${DAY_NUM}" -lt 1 ]] || [[ "${DAY_NUM}" -gt 25 ]]; then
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
