#!/usr/bin/env python3
"""JLPT N4 목록(vendor/jlpt/n4.csv) 정리 규칙 (N4 설계 2026-11-30 §4-1). N5 규칙(tools/jlpt_n5.py)을 그대로 쓰고 더해서:

- N5 목록과 겹치는 단어는 뺀다(N5에서 배움). 옛날 말(DATED_N4)도 뺀다.
- 원본의 옛 표기·여러 표기 줄은 지금 표기로(FIX). 「回る、回す」는 두 단어로.
- 원본의 영어 뜻 칸은 쓰지 않는다.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jlpt_n5 import ROOT, _first, pruned_n5  # noqa: E402

VENDOR_N4 = os.path.join(ROOT, "vendor", "jlpt", "n4.csv")
DUP_N4 = frozenset({"うかがう"})  # 伺う와 같은 단어(표기만 다름)
DATED_N4 = frozenset({"ワープロ", "タイプ", "ファックス", "汽車", "看護婦", "ステレオ"})
# 원본 표기 → [(지금 표기, 읽기)]
FIX = {"落る": [("落ちる", "おちる")], "落す": [("落とす", "おとす")], "楽む": [("楽しむ", "たのしむ")],
       "堅": [("固い", "かたい")], "真中": [("真ん中", "まんなか")], "答": [("答え", "こたえ")],
       "回る、回す": [("回る", "まわる"), ("回す", "まわす")],
       # 원본 읽기 칸이 비었거나 한자로 적힌 줄
       "いただく": [("いただく", "いただく")], "ごらんになる": [("ごらんになる", "ごらんになる")], "かまう": [("かまう", "かまう")],
       "お金持ち": [("お金持ち", "おかねもち")], "下る": [("下がる", "さがる")]}  # 下る를 さがる로 적은 줄 = 下がる
N4_TOTAL = 628  # 정리한 N4 목록 수(범위 시험 기준)


def pruned_n4(path=VENDOR_N4):
    n5 = {w["jp"] for w in pruned_n5()}
    out, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            jp, reading = _first(r["expression"]), _first(r["reading"])
            if reading.endswith("する") and not jp.endswith("する"):
                reading = reading[:-2]  # 「入学 にゅうがくする」: 읽기 칸에만 붙은 する
            for jp2, rd in FIX.get(jp, [(jp, reading)]):
                if "～" in jp2 or "〜" in jp2 or "～" in rd or jp2 in DATED_N4 or jp2 in DUP_N4 or jp2 in n5 or (jp2, rd) in seen:
                    continue
                seen.add((jp2, rd))
                out.append({"jp": jp2, "reading": rd})
    return out
