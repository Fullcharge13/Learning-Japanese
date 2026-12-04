"""JLPT N3·N2·N1 (N3~N1 설계 2026-12-03). 급수마다 같은 규칙."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from jlpt_levels import TOTAL, lower_words, pruned  # noqa: E402

LV = ["N3", "N2", "N1"]


@pytest.mark.parametrize("lv", LV)
def test_pruned_count(lv):
    assert len(pruned(lv)) == TOTAL[lv]


@pytest.mark.parametrize("lv", LV)
def test_no_tilde_or_list_marks(lv):
    assert not [w for w in pruned(lv) if any(c in w["jp"] + w["reading"] for c in "～〜、,;()（）")]


@pytest.mark.parametrize("lv", LV)
def test_no_lower_level_overlap(lv):
    low = lower_words(lv)
    assert not [w["jp"] for w in pruned(lv) if w["jp"] in low]


@pytest.mark.parametrize("lv", LV)
def test_no_duplicates(lv):
    ps = [(w["jp"], w["reading"]) for w in pruned(lv)]
    assert len(ps) == len(set(ps))
