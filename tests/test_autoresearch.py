from chipforge.autoresearch.ledger import read_ledger
from chipforge.autoresearch.loop import run_autoresearch
from chipforge.specs import baseline_spec


def test_research_improves_and_logs(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    start = baseline_spec()
    res = run_autoresearch(start, iterations=60, seed=0, ledger_path=ledger)

    assert res.baseline.feasible
    assert res.best_eval.feasible
    assert res.best_eval.score > res.baseline.score
    assert res.improved
    assert len(res.kept) >= 1

    rows = read_ledger(ledger)
    assert len(rows) == len(res.records)
    assert rows[0]["iteration"] == 0
    assert rows[0]["reason"] == "baseline"


def test_research_is_deterministic_for_a_seed():
    a = run_autoresearch(baseline_spec(), iterations=25, seed=3)
    b = run_autoresearch(baseline_spec(), iterations=25, seed=3)
    assert a.best_spec == b.best_spec
    assert a.best_eval.score == b.best_eval.score


def test_research_never_keeps_infeasible():
    res = run_autoresearch(baseline_spec(), iterations=40, seed=1)
    for row in res.records:
        if row.get("kept"):
            assert row["feasible"]
