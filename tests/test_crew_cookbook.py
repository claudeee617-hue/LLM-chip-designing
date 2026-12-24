from chipforge.cookbook.agent import run_agent
from chipforge.cookbook.tools import TOOLS, run_tool
from chipforge.crew.crew_runner import ROLES, run_crew
from chipforge.evaluate import evaluate
from chipforge.specs import baseline_spec


def test_crew_runs_offline_and_writes_artifacts(tmp_path):
    result = run_crew("Design an 8x8 INT8 tile for LLM inference.", out_dir=tmp_path)
    assert result.mode == "offline"
    assert result.spec.array_n == 8
    assert len(result.transcript) == len(ROLES)
    assert result.proposals
    assert (tmp_path / "spec.json").exists()
    assert (tmp_path / "mat8_accel.sv").exists()
    assert (tmp_path / "tb_mat8_accel.sv").exists()


def test_proposals_name_timing_problem():
    spec = baseline_spec().with_(freq_mhz=1600, pipeline_stages=1)
    result = run_crew("bad clock")
    # run_crew uses baseline_spec-derived spec; call suggestions via tool path
    from chipforge.crew.crew_runner import suggest_proposals

    proposals = suggest_proposals(spec, evaluate(spec))
    assert any("Timing fails" in p for p in proposals)
    assert result.proposals


def test_tools_and_handlers_match():
    names = {t["name"] for t in TOOLS}
    assert names == {
        "propose_spec",
        "run_verification",
        "estimate_ppa",
        "run_autoresearch",
        "suggest_optimizations",
    }
    out = run_tool("propose_spec", {"idea": "4x4 INT8"})
    assert "spec" in out and "evaluation" in out
    assert run_tool("does_not_exist", {})["error"].startswith("unknown tool")


def test_agent_offline_runs_all_steps():
    result = run_agent(iterations=20)
    assert result["mode"] == "offline"
    assert result["best_score"] > result["baseline_score"]
    tools_used = [s["tool"] for s in result["steps"]]
    assert tools_used == [
        "propose_spec",
        "estimate_ppa",
        "run_verification",
        "run_autoresearch",
        "suggest_optimizations",
    ]
    assert "chipforge design report" in result["report"]
