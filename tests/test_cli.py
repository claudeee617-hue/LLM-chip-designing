from chipforge.cli import main


def test_cli_design(tmp_path):
    out = tmp_path / "design"
    code = main(["design", "--out", str(out)])
    assert code == 0
    for name in ("spec.json", "mat8_accel.sv", "tb_mat8_accel.sv", "report.md", "crew_transcript.json"):
        assert (out / name).exists(), name


def test_cli_research_and_verify(tmp_path):
    out = tmp_path / "research"
    code = main(["research", "--iters", "15", "--out", str(out)])
    assert code == 0
    assert (out / "ledger.jsonl").exists()
    assert (out / "summary.md").exists()
    assert main(["verify", "--spec", str(out / "spec.json")]) == 0
