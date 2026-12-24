"""Analytical PPA (power, performance, area) proxy for the mat8 tile.

This is a transparent first-order model, not a sign-off flow. Each
constant is documented so you can tune it against your own synthesis
numbers. The point is to give the search loop a real trade-off surface:

- larger array_n: more peak GOPS, but area and leakage grow with N^2
- higher frequency: more GOPS, but power grows and timing caps it
- more pipeline stages: higher timing cap, slightly lower utilization
- larger SRAM: removes memory stalls, costs area and leakage
- smaller acc_width: saves area, loses accuracy to overflow
"""

from __future__ import annotations

from dataclasses import dataclass

from ..specs import ChipSpec

# --- Proxy constants ------------------------------------------------------
AREA_MAC_MM2 = 4.0e-4            # one INT8 MAC at 7nm
AREA_REG_BIT_MM2 = 2.0e-6        # one register bit
AREA_SRAM_BIT_MM2 = 1.2e-6       # one SRAM bit
LEAKAGE_MW_PER_MM2 = 8.0         # static power per mm^2
COMPUTE_UW_PER_MAC_PER_MHZ = 0.06  # dynamic energy per MAC per MHz
SRAM_UW_PER_KB_PER_MHZ = 2.0     # dynamic energy per KB SRAM per MHz
BASE_FREQ_MHZ = 400.0            # single-stage, 7nm, N=2 timing base
WIRE_PENALTY_PER_MAC_ROW = 0.06  # wire delay growth with array size
VREF = 0.75                      # nominal voltage
NODE_AREA_SCALE = {7: 1.0, 14: 2.3, 28: 5.0}  # larger node = bigger area


@dataclass(frozen=True)
class PPAMetrics:
    area_mm2: float
    power_mw: float
    peak_gops: float
    effective_gops: float
    utilization: float
    gops_per_watt: float
    max_feasible_freq_mhz: float
    timing_ok: bool
    area_ok: bool
    power_ok: bool

    @property
    def feasible(self) -> bool:
        return self.timing_ok and self.area_ok and self.power_ok

    def to_dict(self) -> dict:
        return {
            "area_mm2": round(self.area_mm2, 4),
            "power_mw": round(self.power_mw, 3),
            "peak_gops": round(self.peak_gops, 2),
            "effective_gops": round(self.effective_gops, 2),
            "utilization": round(self.utilization, 3),
            "gops_per_watt": round(self.gops_per_watt, 1),
            "max_feasible_freq_mhz": round(self.max_feasible_freq_mhz, 1),
            "timing_ok": self.timing_ok,
            "area_ok": self.area_ok,
            "power_ok": self.power_ok,
        }


def _scale(spec: ChipSpec) -> float:
    return NODE_AREA_SCALE.get(spec.process_node_nm, 1.0)


def _wire_factor(array_n: int) -> float:
    return 1.0 + WIRE_PENALTY_PER_MAC_ROW * max(0, array_n - 2)


def max_feasible_freq(spec: ChipSpec) -> float:
    """Highest clock the timing model allows for this spec."""
    scale = _scale(spec)
    node_speed = 1.0 / (scale ** 0.25)
    return BASE_FREQ_MHZ * spec.pipeline_stages * node_speed / _wire_factor(spec.array_n)


def estimate_ppa(spec: ChipSpec) -> PPAMetrics:
    scale = _scale(spec)
    n = spec.array_n
    macs = n * n

    # Area
    mac_area = macs * AREA_MAC_MM2 * scale
    reg_bits = macs * spec.acc_width + 2 * n * spec.data_width
    reg_area = reg_bits * AREA_REG_BIT_MM2 * scale
    sram_area = spec.sram_kb * 1024 * 8 * AREA_SRAM_BIT_MM2 * scale
    area = mac_area + reg_area + sram_area

    # Power
    v_ratio = spec.voltage / VREF
    v_quad = v_ratio * v_ratio
    p_compute = macs * COMPUTE_UW_PER_MAC_PER_MHZ * spec.freq_mhz / 1000.0 * v_quad * scale
    p_sram = spec.sram_kb * SRAM_UW_PER_KB_PER_MHZ * spec.freq_mhz / 1e6 * v_ratio * scale
    p_leak = area * LEAKAGE_MW_PER_MM2 * v_ratio
    power = p_compute + p_sram + p_leak

    # Performance
    peak_gops = 2.0 * macs * spec.freq_mhz / 1000.0
    util_mem = min(1.0, spec.sram_kb / (macs * 4.0))
    util_pipe = spec.pipeline_stages / (spec.pipeline_stages + 1.0)
    utilization = util_mem * util_pipe
    effective_gops = peak_gops * utilization
    gops_per_watt = effective_gops / (power / 1000.0)

    max_f = max_feasible_freq(spec)
    timing_ok = spec.freq_mhz <= max_f + 1e-6
    return PPAMetrics(
        area_mm2=area,
        power_mw=power,
        peak_gops=peak_gops,
        effective_gops=effective_gops,
        utilization=utilization,
        gops_per_watt=gops_per_watt,
        max_feasible_freq_mhz=max_f,
        timing_ok=timing_ok,
        area_ok=area <= spec.max_area_mm2,
        power_ok=power <= spec.max_power_mw,
    )
