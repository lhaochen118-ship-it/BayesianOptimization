import numpy as np
import pytest

from experiments.crkpe.analyze import score_run, paired_summary, validate_shard_keys, empirical_cvar90


def test_s13_ties_joint_point_vs_pair_and_null_epochs():
    f = [1., 1., 0.]
    lo = np.array([[0., 0., 1.], [0., 0., 1.], [-1., -1., 0.]])
    ep = {"commit_status": "completed", "active_prev": [0, 1, 2], "active_next": [1], "lower": lo, "upper": lo,
          "point_lower": np.asarray(f), "point_upper": np.asarray(f)}
    row = score_run(f, [0, 1, 2], [ep], [1], normalization_B=1)
    assert row["joint_coverage"] is True and row["optimum_retained"] is True
    assert row["pair_total"] == 6 and row["point_total"] == 3
    assert row["normalized_regret"] == pytest.approx(1 / 6)
    row = score_run(f, [0], [], [0, 1, 2], normalization_B=1)
    assert row["joint_coverage"] is None and row["pair_total"] == 0
    row = score_run(f, [0], [{"commit_status": "nan_no_elimination"}, ep], [1], normalization_B=1)
    assert row["joint_coverage"] is None and row["invalid_epochs"] == 1
    ep["point_lower"] = ep["point_upper"] = np.asarray([1.0, 0.5, 0.0])
    row = score_run(f, [0, 1, 2], [ep], [1], normalization_B=1)
    assert row["pair_block_coverage"] == 1.0 and row["point_block_coverage"] == 0.0
    assert row["point_missed"] == 1 and row["joint_coverage"] is False


def test_s13_keys_checked_and_raw_pair_difference_when_baseline_at_zero():
    rows = [{"policy": "p", "instance": 1, "rep": 0, "normalized_regret": 0.2},
            {"policy": "b", "instance": 1, "rep": 0, "normalized_regret": 0.0}]
    expected = [("p", 1, 0), ("b", 1, 0)]
    validate_shard_keys(rows, expected, key_fields=("policy", "instance", "rep"))
    row = paired_summary(rows, "p", "b", key_fields=("instance", "rep"))
    assert row["aggregate_ratio"] is None and row["mean_diff"] == 0.2
    with pytest.raises(ValueError, match="missing=1"):
        validate_shard_keys(rows[:1], expected, key_fields=("policy", "instance", "rep"))
    with pytest.raises(ValueError, match="duplicate=1"):
        validate_shard_keys(rows + rows[:1], expected, key_fields=("policy", "instance", "rep"))
    with pytest.raises(ValueError, match="incomplete"):
        paired_summary(rows[:1], "p", "b", key_fields=("instance", "rep"))
    assert empirical_cvar90(range(11)) == pytest.approx((10 + 0.1 * 9) / 1.1)
