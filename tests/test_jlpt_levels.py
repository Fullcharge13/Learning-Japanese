"""JLPT N3·N2·N1 (N3~N1 설계 2026-12-03). 급수마다 같은 규칙."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from jlpt_levels import TOTAL, lower_words, pruned  # noqa: E402

LV = ["N3", "N2", "N1"]


@pytest.mark.parametrize("lv", LV)
def test_pruned_count(lv):  # N2: 「こうよう もみじ」「しかく しかくい」 줄은 紅葉·四角い와 같은 말이라 뺌
    assert len(pruned(lv)) == TOTAL[lv]


@pytest.mark.parametrize("lv", LV)
def test_no_tilde_or_list_marks(lv):
    assert not [w for w in pruned(lv) if any(c in w["jp"] + w["reading"] for c in "～〜、,;()（） 　")]


@pytest.mark.parametrize("lv", LV)
def test_no_lower_level_overlap(lv):
    low = lower_words(lv)
    assert not [w["jp"] for w in pruned(lv) if w["jp"] in low]


@pytest.mark.parametrize("lv", LV)
def test_no_duplicates(lv):
    ps = [(w["jp"], w["reading"]) for w in pruned(lv)]
    assert len(ps) == len(set(ps))


def test_level_row_from_chapters():
    from make_lessons import level_row
    rows = [{"chapter": 301, "kind": "word"}, {"chapter": 302, "kind": "grammar"}, {"chapter": 303, "kind": "kanji"},
            {"chapter": 304, "kind": "kanji"}, {"chapter": 305, "kind": "reading"}, {"chapter": 306, "kind": "listening"},
            {"chapter": 307, "kind": "mock"}]
    r = level_row("N3", rows)
    assert (r["kanji_from"], r["reading_ch"], r["listening_ch"], r["mock_ch"]) == (303, 305, 306, 307)
    assert (r["k"], r["m"], r["tag"]) == ("k3-", "m3-", "N3 · ")
    assert r["grammar"].endswith("jlpt-n3-grammar.json") and r["kanji"].endswith("jlpt-n3-kanji.csv")
    assert level_row("N1", [dict(x, chapter=x["chapter"] + 200) for x in rows])["k"] == "k1-"


@pytest.mark.parametrize("lv", LV)
def test_readings_are_kana(lv):
    """읽기 칸이 「する」뿐인 줄(刷る する)도 읽기가 비지 않음"""
    bad = [w for w in pruned(lv) if not w["reading"] or not all("぀" <= c <= "ヿ" or c == "ー" for c in w["reading"])]
    assert not bad, bad
