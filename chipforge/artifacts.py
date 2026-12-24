"""Write the generated design files for one spec to a folder."""

from __future__ import annotations

import json
from pathlib import Path

from .design.rtl import generate_sv, generate_testbench
from .specs import ChipSpec


def write_design_artifacts(spec: ChipSpec, out_dir: str | Path) -> dict[str, str]:
    """Write spec.json, mat8_accel.sv and tb_mat8_accel.sv into out_dir."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    spec_path = out / "spec.json"
    rtl_path = out / "mat8_accel.sv"
    tb_path = out / "tb_mat8_accel.sv"

    spec_path.write_text(json.dumps(spec.to_dict(), indent=2) + "\n")
    rtl_path.write_text(generate_sv(spec))
    tb_path.write_text(generate_testbench(spec))
    return {"spec": str(spec_path), "rtl": str(rtl_path), "testbench": str(tb_path)}
