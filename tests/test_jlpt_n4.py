"""JLPT N4 단어(N4 설계 2026-11-30 §4)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from jlpt_n4 import DATED_N4, N4_TOTAL, pruned_n4  # noqa: E402
from jlpt_n5 import pruned_n5  # noqa: E402


def test_pruned_n4_count():
    assert len(pruned_n4()) == N4_TOTAL


def test_no_tilde():
    assert not [w for w in pruned_n4() if "～" in w["jp"] or "〜" in w["jp"]]


def test_no_n5_overlap():
    n5 = {w["jp"] for w in pruned_n5()}
    assert not [w["jp"] for w in pruned_n4() if w["jp"] in n5]


def test_no_dated_and_fixed_spellings():
    jps = {w["jp"] for w in pruned_n4()}
    assert not jps & DATED_N4
    assert {"落ちる", "落とす", "楽しむ", "固い", "回る", "回す", "真ん中"} <= jps
    assert not jps & {"落る", "落す", "楽む", "堅", "回る、回す", "真中"}
