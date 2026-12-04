#!/usr/bin/env python3
"""README·카드뉴스에 쓰는 숫자를 데이터에서 센다(손으로 적은 숫자가 낡지 않게, tests/test_readme.py).

    python3 tools/facts.py      # 숫자 표 출력
"""
import csv
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _const(path, name):
    text = open(path, encoding="utf-8").read()
    return json.loads(text.split("export const %s = " % name, 1)[1].split(";\n", 1)[0])


def facts():
    ch = {}
    for p in glob.glob(os.path.join(ROOT, "data", "lessons", "ch*.js")):
        n = int(re.search(r"ch(\d+)\.js$", p).group(1))
        ch[n] = _const(p, "LESSONS")
    talk = [n for n in ch if n < 100]
    jlpt = [n for n in ch if 100 < n < 200]  # N5 (N4는 n4_* 칸)
    data = lambda f: os.path.join(ROOT, "data", f)
    words = list(csv.DictReader(open(data("words.csv"), encoding="utf-8")))
    grammar = json.load(open(data("jlpt-n5-grammar.json"), encoding="utf-8"))["points"]
    kanji = list(csv.DictReader(open(data("jlpt-n5-kanji.csv"), encoding="utf-8")))
    reading = json.load(open(data("jlpt-n5-reading.json"), encoding="utf-8"))["passages"]
    listening = json.load(open(data("jlpt-n5-listening.json"), encoding="utf-8"))["items"]
    items = open(data("items.js"), encoding="utf-8").read()
    badges = open(data("badges.js"), encoding="utf-8").read()
    return {
        "kana": sum(1 for w in words if w["chapter"] in ("1", "2")),
        "talk_words": sum(1 for w in words if w["chapter"] not in ("1", "2")),
        "talk_chapters": len(talk),
        "talk_lessons": sum(len(ch[n]) for n in talk),
        "jlpt_chapters": len(jlpt),
        "jlpt_lessons": sum(len(ch[n]) for n in jlpt),
        "n5_words": len(_const(data("jlpt.js"), "N5_IDS")),
        "n4_words": len(_const(data("jlpt.js"), "N4_IDS")),
        "n4_chapters": len([n for n in ch if 200 < n < 300]),
        "n4_lessons": sum(len(ch[n]) for n in ch if 200 < n < 300),
        "n4_grammar": len(json.load(open(data("jlpt-n4-grammar.json"), encoding="utf-8"))["points"]),
        "n4_kanji": len(list(csv.DictReader(open(data("jlpt-n4-kanji.csv"), encoding="utf-8")))),
        "n4_reading": len(json.load(open(data("jlpt-n4-reading.json"), encoding="utf-8"))["passages"]),
        "n4_listening": len(json.load(open(data("jlpt-n4-listening.json"), encoding="utf-8"))["items"]),
        "n4_mock": len(ch.get(226, [])),
        **{k: v for lv, lo in (("n3", 300), ("n2", 400), ("n1", 500)) for k, v in level_facts(lv, lo, ch).items()},
        "grammar": len(grammar),
        "kanji": len(kanji),
        "reading": len(reading),
        "listening": len(listening),
        "mock": len(ch[max(jlpt)]),
        "badges": len(re.findall(r"^\s*\{ id: \"", badges, re.M)),
        "outfits": len(re.findall(r"price: \d+|unlock: \"streak30\"", items)),
    }


def level_facts(lv, lo, ch):
    """N3~N1 급수 하나의 수(N3~N1 설계): 단어·장·레슨·문법·한자·독해·청해·모의고사"""
    data = lambda f: os.path.join(ROOT, "data", f)  # noqa: E731
    mock = max(n for n in ch if lo < n < lo + 100)
    return {lv + "_words": len(_const(data("jlpt.js"), lv.upper() + "_IDS")),
            lv + "_chapters": len([n for n in ch if lo < n < lo + 100]),
            lv + "_lessons": sum(len(ch[n]) for n in ch if lo < n < lo + 100),
            lv + "_grammar": len(json.load(open(data("jlpt-%s-grammar.json" % lv), encoding="utf-8"))["points"]),
            lv + "_kanji": len(list(csv.DictReader(open(data("jlpt-%s-kanji.csv" % lv), encoding="utf-8")))),
            lv + "_reading": len(json.load(open(data("jlpt-%s-reading.json" % lv), encoding="utf-8"))["passages"]),
            lv + "_listening": len(json.load(open(data("jlpt-%s-listening.json" % lv), encoding="utf-8"))["items"]),
            lv + "_mock": len(ch[mock])}


def readme_phrases(f):
    """README에 꼭 있어야 하는 숫자 문구"""
    return ["레슨 %d개" % f["talk_lessons"], "N5 단어 %d개" % f["n5_words"], "문법 %d항목" % f["grammar"],
            "한자 %d자" % f["kanji"], "독해 %d편" % f["reading"], "청해 %d문제" % f["listening"],
            "모의고사 %d회" % f["mock"], "JLPT 레슨 %d개" % f["jlpt_lessons"], "배지 %d개" % f["badges"],
            "축제 의상 %d벌" % f["outfits"], "N4 단어 %d개 · 문법 %d항목 · 한자 %d자 · 독해 %d편 · 청해 %d문제 · 모의고사 %d회 · %d장" % (
                f["n4_words"], f["n4_grammar"], f["n4_kanji"], f["n4_reading"], f["n4_listening"], f["n4_mock"], f["n4_chapters"])] + [
            "%s 단어 %s개 · 문법 %d항목 · 한자 %s자 · 독해 %d편 · 청해 %d문제 · 모의고사 %d회 · %d장 · 레슨 %s개" % (
                lv.upper(), format(f[lv + "_words"], ","), f[lv + "_grammar"], format(f[lv + "_kanji"], ","), f[lv + "_reading"],
                f[lv + "_listening"], f[lv + "_mock"], f[lv + "_chapters"], format(f[lv + "_lessons"], ","))
            for lv in ("n3", "n2", "n1")]


if __name__ == "__main__":
    for k, v in facts().items():
        print("%-14s %s" % (k, v))
