"""Regression checks on the real dataset (skipped when it is not downloaded). Expected values are the documented
v0.2 split sizes (CONTINUATION_LOG.md section 4), so a silent change in preprocessing is caught."""
import pytest

from coldpulse.app.replay import data_status

pytestmark = pytest.mark.skipif(bool(data_status()["missing"]), reason="dataset not downloaded")


def test_sensor07_split_sizes_and_causal_purge():
    from coldpulse.experiments.common import load_context

    d = load_context().dataset("SENSOR07", "1min_mean")
    assert d["split"].value_counts().to_dict() == {"train": 7812, "test": 2584, "val": 2554, "purged": 120}
    order = d.loc[d["split"] != "purged", "split"].drop_duplicates().tolist()
    assert order == ["train", "val", "test"]  # strictly chronological, no interleaving
    assert d.index.is_monotonic_increasing
