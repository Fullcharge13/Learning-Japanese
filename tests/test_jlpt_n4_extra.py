"""N4 문법·한자·독해·청해·모의고사 데이터와 생성물 (N4 설계 2026-11-30 §5)."""
import json
import os
import re

from test_jlpt_extra import JA, ROOT, _bare, _js_const, built, plain  # noqa: F401 (built = 생성 fixture)

G4 = os.path.join(ROOT, "data", "jlpt-n4-grammar.json")
N4_GRAMMAR_CH = [215] * 6 + [216] * 6 + [217] * 6 + [218] * 6 + [219] * 6


# ---- 문법 (215~219) ----
def test_n4_grammar_points():
    from make_lessons import load_grammar
    ps = load_grammar(G4)
    assert [p["id"] for p in ps] == ["g4-%02d" % i for i in range(1, 31)]
    assert [p["chapter"] for p in ps] == N4_GRAMMAR_CH


def test_n4_grammar_items():
    from make_lessons import load_grammar
    for p in load_grammar(G4):
        assert len(p["items"]) >= 5 and not _bare(p["explain"]), p["id"]
        builds = [it for it in p["items"] if it["type"] == "build"]
        assert len(builds) >= 1, p["id"]
        for it in p["items"]:
            if it["type"] == "fill":
                opts = [it["answer"]] + it["wrong"]
                assert len(opts) == 4 and len({plain(o) for o in opts}) == 4, (p["id"], opts)
                assert not any(_bare(s) for s in [it["pre"], it["post"]] + opts), (p["id"], it)
                assert it["ko"], p["id"]
            else:
                assert 3 <= len(it["lines"]) <= 6 and len(set(it["lines"])) == len(it["lines"]), (p["id"], it)
                assert not any(_bare(x) for x in it["lines"]), it
                for a in it.get("accept", []):
                    assert sorted(a) == sorted(it["lines"]) and a != it["lines"], (p["id"], a)


def test_n4_grammar_built(built):
    for n in range(215, 220):
        ch = _js_const(built / ("ch%d.js" % n), "CHAPTER")
        ls = _js_const(built / ("ch%d.js" % n), "LESSONS")
        assert ch["title"] == "N4 · %d장 문법 %d" % (n - 200, n - 214)
        assert len(ls) == 7 and ls[-1].get("isExam")
    cs = {c["id"]: c for c in _js_const(built / "concepts.js", "CONCEPTS")}
    assert cs["g4-01"]["chapter"] == 215 and cs["g4-01"]["name"].startswith("문법 · N4 · ")


# ---- 한자 (220~223) ----
K4 = os.path.join(ROOT, "data", "jlpt-n4-kanji.csv")


def _k4():
    import csv
    return list(csv.DictReader(open(K4, encoding="utf-8")))


def test_n4_kanji_all_166():
    v = json.load(open(os.path.join(ROOT, "vendor", "kanji", "n4.json"), encoding="utf-8"))
    rows = _k4()
    assert sorted(r["kanji"] for r in rows) == sorted(v) and len(rows) == 166
    assert {int(r["chapter"]) for r in rows} == {220, 221, 222, 223}
    for r in rows:
        assert r["ko"].strip() and 4 <= sum(1 for x in rows if x["chapter"] == r["chapter"] and x["unit"] == r["unit"]) <= 6, r


def test_n4_kanji_readings_handwritten():
    v = json.load(open(os.path.join(ROOT, "vendor", "kanji", "n4.json"), encoding="utf-8"))
    hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
    for r in _k4():
        on = [x for x in r["on"].split("·") if x != "-"]
        kun = [x for x in r["kun"].split("·") if x != "-"]
        assert on or kun, r
        assert all(re.fullmatch(r"[ァ-ヶー]+", x) for x in on) and all(re.fullmatch(r"[ぁ-ゖ]+(\([ぁ-ゖ]+\))?", x) for x in kun), r
        assert all(hira(x) in [y.replace(".", "").replace("-", "") for y in v[r["kanji"]]["on"]] for x in on), r


def test_n4_kanji_built(built):
    ids = set()
    for n in range(220, 224):
        ch = _js_const(built / ("ch%d.js" % n), "CHAPTER")
        assert ch["title"] == "N4 · %d장 한자 %d" % (n - 200, n - 219)
        owner = {}
        for l in _js_const(built / ("ch%d.js" % n), "LESSONS")[:-1]:
            ks = [it["kind"] for it in l["items"]]
            assert ks == sorted(ks, key=lambda k: k != "kanji-read"), l["id"]
            for it in l["items"]:
                ids.add(it["concept"])
                assert owner.setdefault(plain(it["say"]), it["concept"]) == it["concept"], it
    assert len(ids) >= 150 and all(i.startswith("k4-") for i in ids)  # 단어가 없는 몇 자는 카드만(원장 기록)


# ---- 독해 (224) · 청해 (225) ----
R4 = os.path.join(ROOT, "data", "jlpt-n4-reading.json")
L4 = os.path.join(ROOT, "data", "jlpt-n4-listening.json")


def test_n4_reading_data():
    from make_lessons import load_reading
    d = load_reading(R4)
    ps = d["passages"]
    assert [p["id"] for p in ps] == ["r4-%02d" % i for i in range(1, 13)]
    assert [p["lesson"] for p in ps] == [1] * 3 + [2] * 3 + [3] * 3 + [4] * 3
    for p in ps:
        assert p["title"] and p["ko"] and not _bare(p["text"]) and len(p["questions"]) == 2, p["id"]
        for q in p["questions"]:
            assert len({plain(o) for o in q["options"]}) == 4 and not any(_bare(o) for o in [q["q"]] + q["options"]), q
    assert all(len(re.sub(r"\s", "", plain(p["text"]))) >= 250 for p in ps if p["lesson"] == 3)


def test_n4_listening_data():
    from make_lessons import load_listening
    its = load_listening(L4)["items"]
    assert [i["id"] for i in its] == ["l4-%02d" % n for n in range(1, 21)]
    for i in its:
        n = 3 if i["lesson"] in (3, 4) else 4
        assert len(i["options"]) == n and len({plain(o) for o in i["options"]}) == n, i["id"]
        if i["lesson"] in (1, 2):
            lines = i["say"].split("\n")
            assert 3 <= len(lines) <= 5 and all(re.match(r"^[男女]：", l) for l in lines) and not any(_bare(l[2:]) for l in lines), i["id"]
        if i["lesson"] in (1, 2, 4):
            assert not JA.search(i["q"]), i["id"]


def test_n4_reading_listening_built(built):
    assert _js_const(built / "ch224.js", "CHAPTER")["title"] == "N4 · 24장 독해"
    assert _js_const(built / "ch225.js", "CHAPTER")["title"] == "N4 · 25장 청해"
    cs = {c["id"]: c for c in _js_const(built / "concepts.js", "CONCEPTS")}
    assert cs["r4-01"]["name"].startswith("독해 · N4 · ") and cs["l4-01"]["name"] == "청해 · N4 · 1"


# ---- 모의고사 (226) ----
MOCK_MIX = {"kanji-read": 4, "kanji-write": 3, None: 4, "grammar": 4, "build": 2, "reading": 2, "listen": 6}


def test_n4_mock_three_25(built):
    ls = _js_const(built / "ch226.js", "LESSONS")
    assert _js_const(built / "ch226.js", "CHAPTER")["title"] == "N4 · 26장 모의고사"
    assert [l["title"] for l in ls] == ["모의고사 1", "모의고사 2", "모의고사 3"]
    for l in ls:
        mix = {}
        for it in l["items"]:
            mix[it.get("kind")] = mix.get(it.get("kind"), 0) + 1
        assert l["isExam"] and len(l["items"]) == 25 and mix == MOCK_MIX, (l["id"], mix)
        for it in l["items"]:
            if it.get("kind") == "listen":
                assert it["qSay"] and not JA.search(it["q"]) and it["concept"].startswith("m4-"), it
        qs = [it["q"] for it in l["items"] if it.get("kind") == "listen"]
        assert sum("뜻" in q for q in qs) == 4 and sum("대답" in q for q in qs) == 2, qs
    cs = {c["id"] for c in _js_const(built / "concepts.js", "CONCEPTS")}
    assert {it["concept"] for l in ls for it in l["items"]} <= cs
