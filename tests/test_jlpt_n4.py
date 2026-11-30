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


# ---- N4 단어 표 data/jlpt-n4.csv (Task 3) ----
import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402

from jlpt_n5 import forms, load_jlpt, plain, reading  # noqa: E402
from jmdict_subset import candidates  # noqa: E402
from make_lessons import BARE_KANJI, RUBY, load_examples, load_words  # noqa: E402

N4_CSV = os.path.join(ROOT, "data", "jlpt-n4.csv")
WORDS = {w["id"]: w for w in csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8"))}
POS = {w["pos"] for w in WORDS.values()} - {"kana"}
CONTEXT_POS = {"verb", "adv", "pron", "expr", "particle"}


def _rows():
    return load_jlpt(N4_CSV)


def test_n4_coverage():
    keys = set()
    for r in _rows():
        keys |= {(f, reading(r["jp"])) for f in forms(plain(r["jp"]))} | {(f, f) for f in forms(reading(r["jp"]))}
    miss = [w["jp"] for w in pruned_n4() if (w["jp"], w["reading"]) not in keys and (w["reading"], w["reading"]) not in keys]
    assert not miss, miss


def test_n4_ids_unique_and_shared_exist():
    rows = _rows()
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    n5 = {r["id"] for r in load_jlpt()}
    for r in rows:
        if r["shared"]:
            assert r["id"] in WORDS, r
        else:
            assert re.fullmatch(r"c2(0[1-9]|1[0-4])-\d{3}", r["id"]) and r["id"] not in WORDS and r["id"] not in n5, r


def test_n4_chapters_units():
    by = {}
    for r in _rows():
        assert 201 <= r["chapter"] <= 214, r
        by.setdefault(r["chapter"], {}).setdefault(r["unit"], []).append(r)
    assert sorted(by) == list(range(201, 215))
    for ch, units in by.items():
        assert sorted(units) == list(range(1, len(units) + 1)), ch
        for u, rs in units.items():
            assert 6 <= len(rs) <= 8, (ch, u, len(rs))


def test_n4_new_words_complete():
    for r in _rows():
        if not r["shared"]:
            assert not BARE_KANJI.search(RUBY.sub("", r["jp"])), r
            assert r["ko"].strip() and r["pos"] in POS, r


def test_n4_readings_jmdict():
    pairs = {tuple(p) for p in json.load(open(os.path.join(ROOT, "vendor", "jmdict", "subset.json"), encoding="utf-8"))["pairs"]}
    bad = [r["jp"] for r in _rows() if not r["shared"] and r["pos"] != "num" and not any(c in pairs for c in candidates(r["jp"]))]
    assert not bad, bad


def test_n4_context_words_have_examples():
    new = [r for r in _rows() if not r["shared"]]
    words = load_words(os.path.join(ROOT, "data", "words.csv")) + [
        {"id": r["id"], "jp": r["jp"], "ko": r["ko"], "pos": r["pos"]} for r in load_jlpt() + new if not r["shared"]]
    ex = load_examples(os.path.join(ROOT, "data", "examples.csv"), words)
    miss = [r["jp"] for r in new if r["pos"] in CONTEXT_POS and r["id"] not in ex]
    assert not miss, "%d words without example: %s" % (len(miss), miss[:20])


def test_n4_ids_export_and_concepts_once():
    js = open(os.path.join(ROOT, "data", "jlpt.js"), encoding="utf-8").read()
    n4 = json.loads(js.split("export const N4_IDS = ", 1)[1].split(";\n", 1)[0])
    assert n4 == [r["id"] for r in _rows()]
    cs = open(os.path.join(ROOT, "data", "concepts.js"), encoding="utf-8").read()
    ids = re.findall(r'"id": "([^"]+)"', cs)
    assert len(ids) == len(set(ids))
