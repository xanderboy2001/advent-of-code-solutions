#!/usr/bin/env bash

set -euo pipefail

function usage() {
  echo "Usage: $0 [<year> <day>]" >&2
  exit 1
}

function today() {
  local year
  year=$(date +%Y)
  local day_num
  day_num=$(date +%d)

  if [[ ${day_num} -gt 25 ]]; then
    local date
    date=$(date +%m/%d)
    echo "Error: There are no puzzles after the 25th. Today is ${date}" >&2
    exit 1
  fi
  echo "${year}" "${day_num}"
}

function today_folder() {
  local year="$1"
  local day="$2"
  echo "${year}/day${day}"
}

# shellcheck disable=SC2120
function project_root() {
  if [[ "$#" -gt 1 ]]; then
    echo "Error: invalid arguments for project_root()" >&2
    return 1
  fi

  local current_dir
  if [[ "$#" -eq 1 ]]; then
    current_dir="$1"
  else
    current_dir=$(dirname "$0")
  fi

  current_dir=$(cd "${current_dir}" && pwd)

  while true; do
    if [[ -d "${current_dir}/.git" ]]; then
      echo "${current_dir}"
      return 0
    fi

    if [[ "${current_dir}" == "${HOME}" || "${current_dir}" == "/" ]]; then
      break
    fi

    current_dir=$(dirname "${current_dir}")
  done

  echo "Error: searched up to ${current_dir} and couldn't find the project root (directory containing .git)" >&2
  return 1
}

if [[ "$#" -eq 0 ]]; then
  today_output=$(today)
  read -r year day_num <<< "${today_output}"
  set -- "${year}" "${day_num}"
elif [[ "$#" -ne 2 ]]; then
  usage
fi

root_dir=$(project_root)
folder=$(today_folder "$1" "$2")

full_path="${root_dir}/${folder}"

main_py_path="${full_path}/main.py"

if [[ ! -f "${main_py_path}" ]]; then
  echo "Error: ${main_py_path} not found" >&2
  exit 1
fi

cd "${full_path}" && uv run main.py
