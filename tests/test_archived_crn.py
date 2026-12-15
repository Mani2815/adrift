"""Recompute the primary Protocol B result without training or Docker."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import wilcoxon


def test_archived_crn_pairs():
    root = Path(__file__).resolve().parents[1]
    results = root / "evaluation/results/camera_ready_reproducible"
    run = "20261012T230042Z"
    rows = pd.read_csv(results / f"raw_trials_{run}.csv")
    assert len(rows) == 140 and rows.valid.all()
    assert rows.injection_count.gt(0).all() and rows.recovery_trigger_count.gt(0).all()
    assert rows.trial_length.eq(250).all()
    np.testing.assert_allclose(
        100 * rows.recovery_success_count / rows.recovery_trigger_count,
        rows.success_rate_pct, atol=0.00005, rtol=0,
    )
    keys = ["scenario", "eval_seed"]
    assert rows.groupby(keys).stream_fingerprint.nunique().eq(1).all()
    paired = rows.pivot(index=keys, columns="engine", values="success_rate_pct")
    assert paired.shape == (70, 2) and not paired.isna().any().any()
    rule, ppo = paired["Baseline Rule Engine"], paired["PPO Agent"]
    summary = pd.read_csv(results / f"overall_summary_{run}.csv").set_index("engine")
    np.testing.assert_allclose(paired.mean(), summary.loc[paired.columns, "success_rate_mean"])
    assert (rule == ppo).sum() == 58
    observed = wilcoxon(rule, ppo, alternative="two-sided", method="approx")
    saved = pd.read_csv(results / f"wilcoxon_{run}.csv").set_index("metric").loc["success_rate_pct"]
    assert observed.statistic == saved.wilcoxon_stat == 28
    assert observed.pvalue == pytest.approx(saved.p_value)
