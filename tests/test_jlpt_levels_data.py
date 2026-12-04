"""JLPT N3·N2·N1 데이터와 생성물 (N3~N1 설계 2026-12-03 §2~§5). 급수마다 같은 규칙."""
import csv
import json
import os
import re
import sys

import pytest

from test_jlpt_extra import JA, ROOT, _bare, _js_const, built, plain  # noqa: F401 (built = 생성 fixture)

sys.path.insert(0, os.path.join(ROOT, "tools"))
from jlpt_levels import pruned  # noqa: E402
from jlpt_n5 import forms, load_jlpt, reading  # noqa: E402
from make_lessons import BARE_KANJI, RUBY, level_chapters, load_examples, load_words  # noqa: E402

LV = ["N3", "N2", "N1"]
WORDS = {w["id"]: w for w in csv.DictReader(open(os.path.join(ROOT, "data", "words.csv"), encoding="utf-8"))}
POS = {w["pos"] for w in WORDS.values()} - {"kana"}
CONTEXT_POS = {"verb", "adv", "pron", "expr", "particle"}


def _base(lv):
    return (6 - int(lv[1])) * 100


def _rows(lv):
    return load_jlpt(os.path.join(ROOT, "data", "jlpt-%s.csv" % lv.lower()))


def _chs(lv, kind):
    return [c["chapter"] for c in level_chapters(lv) if c["kind"] == kind]


def _data(lv, what):
    return os.path.join(ROOT, "data", "jlpt-%s-%s" % (lv.lower(), what))


# ---- 단어 ----
@pytest.mark.parametrize("lv", LV)
def test_coverage(lv):
    keys = set()
    for r in _rows(lv):
        keys |= {(f, reading(r["jp"])) for f in forms(plain(r["jp"]))} | {(f, f) for f in forms(reading(r["jp"]))}
    miss = [w["jp"] for w in pruned(lv) if (w["jp"], w["reading"]) not in keys and (w["reading"], w["reading"]) not in keys]
    assert not miss, miss


@pytest.mark.parametrize("lv", LV)
def test_ids_unique_and_shared(lv):
    rows, lo = _rows(lv), _base(lv)
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        if r["shared"]:
            assert r["id"] in WORDS, r
        else:
            m = re.fullmatch(r"c(\d+)-\d{3}", r["id"])
            assert m and int(m.group(1)) == r["chapter"] and lo < r["chapter"] < lo + 100, r


@pytest.mark.parametrize("lv", LV)
def test_chapters_units(lv):
    by = {}
    for r in _rows(lv):
        by.setdefault(r["chapter"], {}).setdefault(r["unit"], []).append(r)
    assert sorted(by) == _chs(lv, "word") == list(range(_base(lv) + 1, _base(lv) + 1 + len(by)))
    for ch, units in by.items():
        assert sorted(units) == list(range(1, len(units) + 1)) and sum(map(len, units.values())) <= 70, ch
        sizes = [len(u) for u in units.values()]
        assert max(sizes) <= 8 and (len(sizes) == 1 or min(sizes) >= 4), (ch, sizes)


@pytest.mark.parametrize("lv", LV)
def test_level_chapter_count_under_100(lv):
    chs = level_chapters(lv)
    assert [c["chapter"] for c in chs] == list(range(_base(lv) + 1, _base(lv) + 1 + len(chs))) and len(chs) <= 99
    assert [c["kind"] for c in chs][-3:] == ["reading", "listening", "mock"] and len(_chs(lv, "grammar")) == 5


@pytest.mark.parametrize("lv", LV)
def test_new_words_complete(lv):
    for r in _rows(lv):
        if not r["shared"]:
            assert not BARE_KANJI.search(RUBY.sub("", r["jp"])) and "{" not in RUBY.sub("", r["jp"]), r
            assert r["ko"].strip() and r["pos"] in POS, r


# 사전 표제어가 아닌 인사·표현과 と·に가 붙은 부사(원본 목록 그대로)
PHRASES = {"一段と", "行っていらっしゃい", "お元気で", "お待ちください", "さっさと", "しいんと", "それはいけませんね", "やたらに", "煌々と", "だと"}


@pytest.mark.parametrize("lv", LV)
def test_readings_jmdict(lv):
    from jmdict_subset import candidates
    pairs = {tuple(p) for p in json.load(open(os.path.join(ROOT, "vendor", "jmdict", "subset.json"), encoding="utf-8"))["pairs"]}
    bad = [r["jp"] for r in _rows(lv) if not r["shared"] and r["pos"] != "num" and plain(r["jp"]) not in PHRASES
           and not any(c in pairs for c in candidates(r["jp"]))]
    assert not bad, bad


def test_context_words_have_examples():
    words = load_words(os.path.join(ROOT, "data", "words.csv"))
    for lv in ["N5", "N4"] + LV:
        path = os.path.join(ROOT, "data", "jlpt-%s.csv" % lv.lower())
        words += [{"id": r["id"], "jp": r["jp"], "ko": r["ko"], "pos": r["pos"]} for r in load_jlpt(path) if not r["shared"]]
    ex = load_examples(os.path.join(ROOT, "data", "examples.csv"), words)
    for lv in LV:
        miss = [r["jp"] for r in _rows(lv) if not r["shared"] and r["pos"] in CONTEXT_POS and r["id"] not in ex]
        assert not miss, (lv, len(miss), miss[:20])


@pytest.mark.parametrize("lv", LV)
def test_ids_export(lv):
    js = open(os.path.join(ROOT, "data", "jlpt.js"), encoding="utf-8").read()
    got = json.loads(js.split("export const %s_IDS = " % lv, 1)[1].split(";\n", 1)[0])
    assert got == [r["id"] for r in _rows(lv)]


# ---- 문법 ----
@pytest.mark.parametrize("lv", LV)
def test_grammar(lv):
    from make_lessons import load_grammar
    ps = load_grammar(_data(lv, "grammar.json"))
    n = lv[1]
    assert [p["id"] for p in ps] == ["g%s-%02d" % (n, i) for i in range(1, 31)]
    assert [p["chapter"] for p in ps] == [c for c in _chs(lv, "grammar") for _ in range(6)]
    for p in ps:
        assert not _bare(p["explain"]) and not _bare(p["title"]) and len(p["items"]) >= 5, p["id"]
        for it in p["items"]:
            if it["type"] == "fill":
                opts = [it["answer"]] + it["wrong"]
                assert len({plain(o) for o in opts}) == 4 and it["ko"], (p["id"], opts)
                assert not any(_bare(s) for s in [it["pre"], it["post"]] + opts), (p["id"], it)
            else:
                assert 3 <= len(it["lines"]) <= 6 and len(set(it["lines"])) == len(it["lines"]) and not any(_bare(x) for x in it["lines"]), it
                for a in it.get("accept", []):
                    assert sorted(a) == sorted(it["lines"]) and a != it["lines"], (p["id"], a)


# ---- 한자 ----
@pytest.mark.parametrize("lv", LV)
def test_kanji(lv):
    v = json.load(open(os.path.join(ROOT, "vendor", "kanji", "%s.json" % lv.lower()), encoding="utf-8"))
    rows = list(csv.DictReader(open(_data(lv, "kanji.csv"), encoding="utf-8")))
    assert sorted(r["kanji"] for r in rows) == sorted(v)
    assert sorted({int(r["chapter"]) for r in rows}) == _chs(lv, "kanji")
    hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)  # noqa: E731
    for r in rows:
        assert r["ko"].strip() and sum(1 for x in rows if x["chapter"] == r["chapter"] and x["unit"] == r["unit"]) <= 5, r
        on = [x for x in r["on"].split("·") if x != "-"]
        kun = [x for x in r["kun"].split("·") if x != "-"]
        assert on or kun, r
        assert all(re.fullmatch(r"[ァ-ヶー]+", x) for x in on) and all(re.fullmatch(r"[ぁ-ゖ]+(\([ぁ-ゖ]+\))?", x) for x in kun), r
        assert all(hira(x) in [y.replace(".", "").replace("-", "") for y in v[r["kanji"]]["on"]] for x in on), r


@pytest.mark.parametrize("lv", LV)
def test_kanji_without_word_card_only(built, lv):
    """문제 단어가 없는 한자도 생성이 멈추지 않고, 문제 칸이 빈 문제가 없음"""
    for n in _chs(lv, "kanji"):
        for l in _js_const(built / ("ch%d.js" % n), "LESSONS"):
            for it in l["items"]:
                assert it.get("say") or it.get("kanji") or it.get("q"), (l["id"], it)
                if "options" in it:
                    assert len(it["options"]) >= 3 and 0 <= it["answer"] < len(it["options"]) and all(it["options"]), it


# ---- 독해 · 청해 · 모의고사 ----
@pytest.mark.parametrize("lv", LV)
def test_reading(lv):
    from make_lessons import load_reading
    d = load_reading(_data(lv, "reading.json"))
    assert [p["id"] for p in d["passages"]] == ["r%s-%02d" % (lv[1], i) for i in range(1, 13)]
    assert [l["lesson"] for l in d["lessons"]] == [1, 2, 3, 4] and all(l["tip"] and not _bare(l["tip"]) for l in d["lessons"])
    for p in d["passages"]:
        assert p["title"] and p["ko"] and not _bare(p["text"]) and len(p["questions"]) == 2, p["id"]
        for q in p["questions"]:
            assert len({plain(o) for o in q["options"]}) == 4 and not any(_bare(o) for o in [q["q"]] + q["options"]), q


@pytest.mark.parametrize("lv", LV)
def test_listening(lv):
    from make_lessons import load_listening
    d = load_listening(_data(lv, "listening.json"))
    its = d["items"]
    assert [i["id"] for i in its] == ["l%s-%02d" % (lv[1], n) for n in range(1, 21)]
    assert all(l["tip"] and not _bare(l["tip"]) for l in d["lessons"])
    for i in its:
        n = 3 if i["lesson"] in (3, 4) else 4
        assert len(i["options"]) == n and len({plain(o) for o in i["options"]}) == n, i["id"]
        if i["lesson"] in (1, 2):
            lines = i["say"].split("\n")
            assert 3 <= len(lines) <= 9 and all(re.match(r"^[男女]：", l) for l in lines) and not any(_bare(l[2:]) for l in lines), i["id"]
        if i["lesson"] in (1, 2, 4):
            assert not JA.search(i["q"]), i["id"]


MOCK_MIX = {"kanji-read": 4, "kanji-write": 3, None: 4, "grammar": 4, "build": 2, "reading": 2, "listen": 6}


@pytest.mark.parametrize("lv", LV)
def test_mock_three_25(built, lv):
    n = _chs(lv, "mock")[0]
    ls = _js_const(built / ("ch%d.js" % n), "LESSONS")
    assert _js_const(built / ("ch%d.js" % n), "CHAPTER")["title"] == "%s · %d장 모의고사" % (lv, n % 100)
    assert [l["title"] for l in ls] == ["모의고사 1", "모의고사 2", "모의고사 3"]
    for l in ls:
        mix = {}
        for it in l["items"]:
            mix[it.get("kind")] = mix.get(it.get("kind"), 0) + 1
        assert l["isExam"] and len(l["items"]) == 25 and mix == MOCK_MIX, (l["id"], mix)
        for it in l["items"]:
            if it.get("kind") == "listen":
                assert it["qSay"] and not JA.search(it["q"]) and it["concept"].startswith("m%s-" % lv[1]), it
    cs = {c["id"] for c in _js_const(built / "concepts.js", "CONCEPTS")}
    assert {it["concept"] for l in ls for it in l["items"]} <= cs


@pytest.mark.parametrize("lv", LV)
def test_titles_built(built, lv):
    for c in level_chapters(lv):
        ch = _js_const(built / ("ch%d.js" % c["chapter"]), "CHAPTER")
        assert ch["title"] == "%s · %d장 %s" % (lv, c["chapter"] % 100, c["long"]), ch


def test_every_lesson_has_items():
    """문제 없는 레슨은 열자마자 돌아가서 끝낼 수 없고, 뒤 레슨이 다 잠김(최종 검토 Critical)"""
    import glob
    empty = []
    for f in glob.glob(os.path.join(ROOT, "data", "lessons", "ch*.js")):
        empty += [l["id"] for l in _js_const(f, "LESSONS") if not l["items"]]
    assert not empty, empty


def test_n1_kanji_joyo_only():
    """N1 한자는 상용한자만(kanji-data grade 9 = 인명용 한자는 JLPT 범위가 아님)"""
    v = json.load(open(os.path.join(ROOT, "vendor", "kanji", "n1.json"), encoding="utf-8"))
    assert len(v) == 985 and not {"祐", "琳", "麟", "蓉", "亨", "邑"} & set(v)


@pytest.mark.parametrize("lv", LV)
def test_wordless_kanji_get_meaning_question(built, lv):
    """이 급수까지의 단어에 안 나오는 한자도 문제 하나(뜻·음 고르기)를 가짐 → 개념이 복습에 쓰임"""
    ks = {r["kanji"] for r in csv.DictReader(open(_data(lv, "kanji.csv"), encoding="utf-8"))}
    got = set()
    for n in _chs(lv, "kanji"):
        for l in _js_const(built / ("ch%d.js" % n), "LESSONS"):
            got |= {it["concept"][3:] for it in l["items"]}
            for it in l["items"]:
                if it.get("kind") == "kanji-meaning":
                    assert len(set(it["options"])) == 4 and it["options"][it["answer"]] and "{" in it["say"], it
    assert got == ks, sorted(ks - got)[:20]
