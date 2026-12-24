"""ChipSpec: the parameter space of the mat8 INT8 tile.

The spec is the single source of truth for one chip design. Every other
part of chipforge reads it: the RTL generator, the golden model, the
verifier, the PPA proxy, and the autoresearch loop.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, replace
from typing import Any

ARRAY_SIZES = (2, 4, 8, 16, 32)
ACC_WIDTHS = (16, 24, 32)
PIPELINE_STAGES = (1, 2, 3, 4)
SRAM_KB = (64, 128, 256, 512, 1024, 2048)
FREQ_MIN, FREQ_MAX, FREQ_STEP = 200, 1600, 50
PROCESS_NODES = (7, 14, 28)
DATA_WIDTHS = (8,)


@dataclass(frozen=True)
class ChipSpec:
    """One complete design point for the mat8 accelerator."""

    name: str = "mat8-llm-tile"
    array_n: int = 4            # NxN MAC array
    data_width: int = 8         # INT8 operands
    acc_width: int = 16         # accumulator width in bits
    pipeline_stages: int = 1    # stages that set the timing path
    sram_kb: int = 64           # on-chip buffer
    freq_mhz: int = 400         # target clock
    process_node_nm: int = 7    # technology node
    voltage: float = 0.75       # supply voltage
    max_area_mm2: float = 12.0  # area budget
    max_power_mw: float = 150.0  # power budget
    min_accuracy: float = 0.99  # accuracy gate vs exact int32 math

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def with_(self, **changes: Any) -> "ChipSpec":
        return replace(self, **changes)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ChipSpec":
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in known})

    def validate(self) -> list[str]:
        """Return a list of problems. Empty list means the spec is usable."""
        errors: list[str] = []
        if self.array_n not in ARRAY_SIZES:
            errors.append(f"array_n {self.array_n} not in {ARRAY_SIZES}")
        if self.data_width not in DATA_WIDTHS:
            errors.append(f"data_width {self.data_width} not in {DATA_WIDTHS}")
        if self.acc_width not in ACC_WIDTHS:
            errors.append(f"acc_width {self.acc_width} not in {ACC_WIDTHS}")
        if self.pipeline_stages not in PIPELINE_STAGES:
            errors.append(f"pipeline_stages {self.pipeline_stages} not in {PIPELINE_STAGES}")
        if self.sram_kb not in SRAM_KB:
            errors.append(f"sram_kb {self.sram_kb} not in {SRAM_KB}")
        if not (FREQ_MIN <= self.freq_mhz <= FREQ_MAX):
            errors.append(f"freq_mhz {self.freq_mhz} outside [{FREQ_MIN}, {FREQ_MAX}]")
        elif self.freq_mhz % FREQ_STEP != 0:
            errors.append(f"freq_mhz {self.freq_mhz} is not a multiple of {FREQ_STEP}")
        if self.process_node_nm not in PROCESS_NODES:
            errors.append(f"process_node_nm {self.process_node_nm} not in {PROCESS_NODES}")
        if not (0.0 < self.voltage <= 1.2):
            errors.append(f"voltage {self.voltage} outside (0, 1.2]")
        if self.max_area_mm2 <= 0 or self.max_power_mw <= 0:
            errors.append("area and power budgets must be positive")
        if not (0.0 < self.min_accuracy <= 1.0):
            errors.append("min_accuracy must be in (0, 1]")
        return errors


def baseline_spec() -> ChipSpec:
    """A modest first design. It passes the gates but has far to climb."""
    return ChipSpec(acc_width=32, pipeline_stages=2, freq_mhz=600)


def spec_from_idea(idea: str) -> ChipSpec:
    """Turn a plain-text idea into a starter spec.

    Offline heuristic: look for an ``NxN`` size and default to the
    baseline design. The crew replaces this with the LLM output when a
    real model is configured.
    """
    spec = baseline_spec()
    match = re.search(r"(\d+)\s*[xX]\s*(\d+)", idea)
    if match:
        n = int(match.group(1))
        if n in ARRAY_SIZES:
            spec = spec.with_(array_n=n)
    if "int4" in idea.lower():
        # int4 is not modeled yet. Record the limit in the name only.
        spec = spec.with_(name="mat8-llm-tile (int4 requested, int8 modeled)")
    return spec
