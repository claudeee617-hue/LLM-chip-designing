#!/usr/bin/env bash
# Synthesize the generated mat8 RTL with Yosys (generic gate mapping).
# Writes a short stat summary next to the RTL.
# Usage: bash scripts/synth_rtl.sh out/design
set -euo pipefail

dir="${1:-out/design}"
rtl="$dir/mat8_accel.sv"
out="$dir/synth_summary.txt"

if ! command -v yosys >/dev/null 2>&1; then
  echo "yosys not found. Install it first (apt, conda-forge, or micromamba)." >&2
  exit 1
fi

tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

yosys -p "read_verilog -sv $rtl; hierarchy -top mat8_accel; proc; opt; memory; opt; techmap; opt; stat" > "$tmp" 2>&1

{
  echo "Yosys generic synthesis (no target library, so no mm2 or mW yet): $rtl"
  grep -A30 "=== mat8_accel ===" "$tmp" | sed -n '1,/End of script/p' | grep -vE "^(End of script|Warnings:|$)" | sed '/=== mat8_accel ===/!b;n'
} > "$out"
echo "wrote $out"
cat "$out"
