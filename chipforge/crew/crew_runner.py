"""The chip-design crew.

Roles (crewAI pattern):
  Chip Spec Writer -> RTL Designer -> Verification Engineer
  -> PPA Analyst -> Research Optimizer

The roles run as deterministic offline steps. There is no paid API and no
model backend. The design and verification steps are plain Python: they
must be exact and repeatable. The crewAI role pattern is kept; the real
crewAI library is not needed.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..artifacts import write_design_artifacts
from ..design.ppa import PPAMetrics
from ..design.verify import VerificationReport
from ..evaluate import Evaluation, evaluate
from ..specs import ChipSpec, spec_from_idea

ROLES = [
    {"role": "Chip Spec Writer", "goal": "Turn the idea into a ChipSpec that meets the gates."},
    {"role": "RTL Designer", "goal": "Generate the SystemVerilog RTL and a self-checking testbench from the spec."},
    {"role": "Verification Engineer", "goal": "Run the golden-model checks and the RTL structure check."},
    {"role": "PPA Analyst", "goal": "Estimate area, power, performance, and name the bottleneck."},
    {"role": "Research Optimizer", "goal": "Propose concrete next changes for the autoresearch loop."},
]


@dataclass
class CrewResult:
    idea: str
    spec: ChipSpec
    verify: VerificationReport
    ppa: PPAMetrics
    proposals: list[str]
    transcript: list[dict]
    mode: str
    artifacts: dict = field(default_factory=dict)


def suggest_proposals(spec: ChipSpec, ev: Evaluation) -> list[str]:
    """Turn one evaluation into concrete next steps."""
    out: list[str] = []
    if not ev.verify_passed:
        out.append("Fix verification first: " + ev.verify.summary())
    if ev.accuracy < spec.min_accuracy:
        out.append(
            f"Raise acc_width (accuracy {ev.accuracy:.3f} < gate {spec.min_accuracy:.2f}). "
            "acc_width 32 removes overflow loss for LLM workloads."
        )
    if not ev.ppa.timing_ok:
        floor = int(ev.ppa.max_feasible_freq_mhz // 50 * 50)
        out.append(
            f"Timing fails: {spec.freq_mhz} MHz is above the {ev.ppa.max_feasible_freq_mhz:.0f} MHz "
            f"limit. Add pipeline stages or clock at {max(200, floor)} MHz or lower."
        )
    if not ev.ppa.area_ok:
        out.append(
            f"Area {ev.ppa.area_mm2:.2f} mm2 is over the {spec.max_area_mm2} budget. "
            "Shrink array_n or sram_kb."
        )
    if not ev.ppa.power_ok:
        out.append(
            f"Power {ev.ppa.power_mw:.0f} mW is over the {spec.max_power_mw} budget. "
            "Lower freq_mhz or array_n."
        )
    util_mem = min(1.0, spec.sram_kb / (spec.array_n * spec.array_n * 4.0))
    if util_mem < 0.8 and ev.feasible:
        need = min(2048, spec.array_n * spec.array_n * 4)
        out.append(
            f"Memory-limited: SRAM covers {util_mem:.2f} of the array. "
            f"Raise sram_kb to {need} KB to remove stalls."
        )
    if ev.feasible:
        out.append("Design is feasible. Run the autoresearch loop to climb GOPS/W.")
    return out


def run_crew(idea: str, out_dir=None) -> CrewResult:
    transcript: list[dict] = []

    spec = spec_from_idea(idea)
    transcript.append({"role": ROLES[0]["role"], "message": f"Spec: {spec.to_dict()}"})

    artifacts: dict = {}
    if out_dir is not None:
        artifacts = write_design_artifacts(spec, out_dir)
        transcript.append(
            {
                "role": ROLES[1]["role"],
                "message": f"Wrote {artifacts['rtl']} and {artifacts['testbench']}.",
            }
        )
    else:
        transcript.append(
            {"role": ROLES[1]["role"], "message": "RTL generated in memory (no out_dir)."}
        )

    ev = evaluate(spec)
    transcript.append({"role": ROLES[2]["role"], "message": ev.verify.summary()})
    transcript.append(
        {
            "role": ROLES[3]["role"],
            "message": (
                f"score={ev.score:.1f} GOPS/W effective, area={ev.ppa.area_mm2:.3f} mm2, "
                f"power={ev.ppa.power_mw:.2f} mW, timing={'ok' if ev.ppa.timing_ok else 'fail'}"
            ),
        }
    )
    proposals = suggest_proposals(spec, ev)
    transcript.append({"role": ROLES[4]["role"], "message": " | ".join(proposals)})
    return CrewResult(
        idea=idea,
        spec=spec,
        verify=ev.verify,
        ppa=ev.ppa,
        proposals=proposals,
        transcript=transcript,
        mode="offline",
        artifacts=artifacts,
    )
