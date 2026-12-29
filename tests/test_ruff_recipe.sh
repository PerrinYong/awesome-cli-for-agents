#!/usr/bin/env bash
# Run the published one-line recipe with a controlled Ruff and real jq.
set -eu
command -v jq >/dev/null
recipe=$(sed -n '/^# Lint (Ruff)/{n;p;}' skills/cli-for-agents/SKILL.md)
[[ $recipe == *"ruff check"* && $recipe == *"| jq "* ]]

check_recipe() {
  local status=0 output expected=$3
  output=$(ruff_status=$1 diagnostics=$2 bash --noprofile --norc -c '
    set +o pipefail
    ruff() { printf "%s\n" "$diagnostics"; return "$ruff_status"; }
  '"$recipe"'
    result=$?
    if [[ -o pipefail ]]; then exit 99; fi
    exit "$result"
  ') || status=$?
  if [[ $status != "$expected" || $output != "$4" ]]; then
    echo "Ruff=$1: expected status $expected and '$4', got $status and '$output'" >&2
    exit 1
  fi
}

check_recipe 0 '[]' 0 '[]'
check_recipe 1 '[{"filename":"a.py","location":{"row":2,"column":3},"code":"F821","message":"undefined"}]' \
  1 '[{"file":"a.py","line":2,"col":3,"code":"F821","message":"undefined"}]'
# jq exits 5 when the projection tries to iterate over a number.
check_recipe 0 '42' 5 ''
