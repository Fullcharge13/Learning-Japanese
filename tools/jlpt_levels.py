#!/usr/bin/env python3
"""JLPT N3·N2·N1 목록(vendor/jlpt/n3.csv …) 정리 규칙 (N3~N1 설계 2026-12-03 §3). N4 규칙을 급수마다 그대로:

- 접사 줄(～), 아래 급수(N5~ 바로 아래)와 겹치는 단어, 급수 안 중복은 뺀다.
- 표기 칸에 말이 둘(「こうよう もみじ」)인 줄은 다른 줄과 같은 말이라 뺀다.
- 첫 표기·첫 읽기만(「在る; 有る」→ 在る, 「(花を〜) 生ける, 活ける」→ 生ける), 읽기 칸에만 붙은 する는 뗀다.
- 원본의 영어 뜻 칸은 쓰지 않는다.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jlpt_n4 import pruned_n4  # noqa: E402
from jlpt_n5 import ROOT, pruned_n5  # noqa: E402

ORDER = ["N5", "N4", "N3", "N2", "N1"]
SKIP = frozenset({"為る", "清む"})  # 為る: 보통 かな(する·なる는 N5에서), 清む: 澄む의 옛 표기
TOTAL = {"N3": 2103, "N2": 1631, "N1": 2634}  # 정리한 목록 수(범위 시험 기준)


def _first(s):
    s = re.sub(r"\([^)]*\)|（[^）]*）", "", s)
    return re.split(r"[;；,、]", s)[0].strip()


def lower_words(lv):
    """lv보다 아래 급수 정리 목록의 표기"""
    out = {w["jp"] for w in pruned_n5()} | {w["jp"] for w in pruned_n4()}
    for low in ORDER[2:ORDER.index(lv)]:
        out |= {w["jp"] for w in pruned(low)}
    return out


def pruned(lv):
    low = lower_words(lv)
    out, seen = [], set()
    with open(os.path.join(ROOT, "vendor", "jlpt", lv.lower() + ".csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            jp, rd = _first(r["expression"]), _first(r["reading"])
            if rd.endswith("する") and len(rd) > 2 and not jp.endswith("する"):  # 刷る する: 읽기 전체가 する인 줄은 그대로
                rd = rd[:-2]
            if jp in SKIP or "～" in jp or "〜" in jp or "～" in rd or " " in jp or jp in low or (jp, rd) in seen:  # 「こうよう もみじ」: 다른 줄과 같은 말
                continue
            seen.add((jp, rd))
            out.append({"jp": jp, "reading": rd})
    return out


if __name__ == "__main__":
    for lv in ("N3", "N2", "N1"):
        print(lv, len(pruned(lv)))
