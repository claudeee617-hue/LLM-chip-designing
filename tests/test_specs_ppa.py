from chipforge.design.ppa import estimate_ppa, max_feasible_freq
from chipforge.specs import ChipSpec, baseline_spec, spec_from_idea


def test_baseline_is_valid_and_feasible():
    spec = baseline_spec()
    assert spec.validate() == []
    assert estimate_ppa(spec).feasible


def test_validate_flags_bad_values():
    bad = baseline_spec().with_(array_n=3, acc_width=8, freq_mhz=123)
    errors = bad.validate()
    assert len(errors) >= 3


def test_from_dict_roundtrip():
    spec = baseline_spec()
    assert ChipSpec.from_dict(spec.to_dict()) == spec


def test_spec_from_idea_reads_size():
    assert spec_from_idea("Make an 8x8 INT8 tile").array_n == 8
    assert spec_from_idea("something odd").array_n == baseline_spec().array_n


def test_ppa_area_grows_with_array():
    small = baseline_spec().with_(array_n=2)
    large = baseline_spec().with_(array_n=16)
    assert estimate_ppa(large).area_mm2 > estimate_ppa(small).area_mm2


def test_more_pipeline_stages_allow_higher_clock():
    one = baseline_spec().with_(pipeline_stages=1)
    four = baseline_spec().with_(pipeline_stages=4)
    assert max_feasible_freq(four) > max_feasible_freq(one)


def test_timing_flag_catches_overclock():
    spec = baseline_spec().with_(freq_mhz=1600, pipeline_stages=1)
    assert estimate_ppa(spec).timing_ok is False
