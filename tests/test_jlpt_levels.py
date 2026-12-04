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


def test_assign_chapters_units():
    from jlpt_levels import TOPICS, assign
    items = [{"id": i, "topic": 16} for i in range(150)] + [{"id": 1000 + i, "topic": 2} for i in range(13)] + [{"id": 2000, "topic": 4}]
    chs = assign(items, 301)
    # 주제 번호 순서(2 → 4 → 16), 장마다 70 이하, 단원 4~8
    assert [c["topic"] for c in chs] == [2, 4, 16, 16, 16]
    assert [c["chapter"] for c in chs] == [301, 302, 303, 304, 305]
    assert [len(c["words"]) for c in chs] == [13, 1, 50, 50, 50]
    for c in chs:
        sizes = [len(u) for u in c["units"]]
        assert sum(sizes) == len(c["words"]) and all(s <= 8 for s in sizes) and (len(sizes) == 1 or min(sizes) >= 4), sizes
    assert chs[2]["long"] == TOPICS[16][0] + " 1" and chs[1]["long"] == TOPICS[4][0]


def test_symbol_row_as_kana():
    """N2 「× ばつ」은 가나 표기로(후리가나를 달 수 없는 기호)"""
    jps = {w["jp"] for w in pruned("N2")}
    assert "×" not in jps and "ばつ" in jps


def test_spelling_fixes_and_dated():
    """원본의 드문·옛 표기는 지금 표기로, 옛날 말은 뺌(초안·검토에서 표시)"""
    from jlpt_levels import DATED
    n3 = {(w["jp"], w["reading"]) for w in pruned("N3")}
    assert {("付き合う", "つきあう"), ("押さえる", "おさえる"), ("かわいそう", "かわいそう")} <= n3
    assert not {("付合う", "つきあう"), ("押える", "おさえる"), ("文字", "もんじ"), ("反る", "かえる")} & n3
    n2 = {w["jp"] for w in pruned("N2")}
    assert {"なだらか", "引き受ける"} <= n2 and not {"傾らか", "引受る", "スチュワーデス"} & n2 and "便所" in n2
    n1 = {w["jp"] for w in pruned("N1")}
    assert {"とりわけ", "蒸留"} <= n1 and not {"副", "蒸溜", "清ます", "断える", "テレックス"} & n1
    for lv in LV:
        assert not {w["jp"] for w in pruned(lv)} & {d for d in DATED if isinstance(d, str)}
