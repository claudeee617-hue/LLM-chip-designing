from chipforge.design.rtl import generate_sv
from chipforge.design.verify import verify_design
from chipforge.evaluate import design_accuracy, evaluate
from chipforge.specs import baseline_spec


def test_verify_passes_for_baseline():
    report = verify_design(baseline_spec())
    assert report.passed, report.summary()
    assert len(report.checks) == 6


def test_rtl_has_module_and_parameters():
    spec = baseline_spec().with_(array_n=8)
    sv = generate_sv(spec)
    assert "module mat8_accel" in sv
    assert "N      = 8" in sv
    assert "ACC_W  = 32" in sv
    assert "always_ff" in sv


def test_evaluate_baseline_is_feasible():
    ev = evaluate(baseline_spec())
    assert ev.feasible
    assert ev.verify_passed
    assert ev.score > 0


def test_narrow_accumulator_loses_accuracy_at_size_8():
    narrow = baseline_spec().with_(array_n=8, acc_width=16)
    wide = baseline_spec().with_(array_n=8, acc_width=32)
    assert design_accuracy(narrow) < design_accuracy(wide)
    assert design_accuracy(wide) == 1.0


def test_overclocked_design_is_rejected():
    ev = evaluate(baseline_spec().with_(freq_mhz=1600, pipeline_stages=1))
    assert not ev.feasible
    assert any("timing" in r for r in ev.reasons)


def test_invalid_spec_is_rejected():
    ev = evaluate(baseline_spec().with_(array_n=5))
    assert not ev.feasible
    assert ev.score < 0
