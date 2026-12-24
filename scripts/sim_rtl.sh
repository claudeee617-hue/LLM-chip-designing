#!/usr/bin/env bash
# Simulate the generated mat8 RTL + testbench with Icarus Verilog.
# Usage: bash scripts/sim_rtl.sh out/design
set -euo pipefail

dir="${1:-out/design}"
rtl="$dir/mat8_accel.sv"
tb="$dir/tb_mat8_accel.sv"

if ! command -v iverilog >/dev/null 2>&1; then
  echo "iverilog not found. Install it first: sudo apt-get install -y iverilog" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

iverilog -g2012 -o "$tmp/mat8.vvp" "$rtl" "$tb"
vvp "$tmp/mat8.vvp"
