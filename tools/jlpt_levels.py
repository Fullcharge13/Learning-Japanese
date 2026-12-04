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
KANA_FORM = {"×": "ばつ"}  # 기호는 후리가나를 달 수 없어 가나로
SKIP = frozenset({"為る", "清む", "清ます", "断える", "生意気な", "惨めな", "思いっきり", "叔父さん"})
# 生意気な·惨めな·思いっきり·叔父さん: 生意気·みじめ·思い切り·叔父 줄과 같은 말(보기에 같이 나오면 정답이 둘)  # 為る: 보통 かな(する·なる는 N5에서), 清む·清ます·断える: 澄む·澄ます·絶える의 드문 표기
# 원본의 드문·옛 표기 → 지금 표기(초안·검토에서 찾음). (표기, 읽기) → 새 표기
SPELL = {("付合う", "つきあう"): "付き合う", ("押える", "おさえる"): "押さえる", ("可愛そう", "かわいそう"): "かわいそう",
         ("否", "いや"): "いや", ("只", "ただ"): "ただ", ("唯", "たった"): "たった", ("偶", "たま"): "たま",
         ("傾らか", "なだらか"): "なだらか", ("引受る", "ひきうける"): "引き受ける", ("副", "とりわけ"): "とりわけ",
         ("蒸溜", "じょうりゅう"): "蒸留", ("おおまかな", "おおまかな"): "おおまか", ("兆", "きざし"): "兆し", ("摩する", "さする"): "摩る",
         ("知合い", "しりあい"): "知り合い", ("切替", "きりかえ"): "切り替え"}  # 최종 검토: 드문 표기
READING_FIX = {("欲深い", "よくふかい"): "よくぶかい", ("おおまかな", "おおまかな"): "おおまか"}  # JMdict: よくぶかい
# 옛날 말(초안의 dated 표시 + 검토). 표기, 또는 (표기, 읽기)
DATED = frozenset({("文字", "もんじ"), ("反る", "かえる"), ("唯", "ただ"), "タイプライター",
                   "インキ", "貸間", "カセット", "助教授", "スチュワーデス", "塵紙", "洋品店",
                   "ネガ", "エアメール", "汽船", "蔵相", "タイピスト", "給う", "テレックス", "夜具", "ヤング", "ビールス"})
TOTAL = {"N3": 2098, "N2": 1618, "N1": 2623}  # 정리한 목록 수(범위 시험 기준)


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
            jp = KANA_FORM.get(jp, jp)
            if jp in DATED or (jp, rd) in DATED:
                continue
            if rd.endswith("する") and len(rd) > 2 and not jp.endswith("する"):  # 刷る する: 읽기 전체가 する인 줄은 그대로
                rd = rd[:-2]
            jp, rd = SPELL.get((jp, rd), jp), READING_FIX.get((jp, rd), rd)  # 摩する さする → 摩る さする(する 떼기보다 뒤에)
            if jp in SKIP or "～" in jp or "〜" in jp or "～" in rd or " " in jp or jp in low or (jp, rd) in seen:  # 「こうよう もみじ」: 다른 줄과 같은 말
                continue
            seen.add((jp, rd))
            out.append({"jp": jp, "reading": rd})
    return out


# 단어 장 주제(N3~N1 설계 §3): 번호 순서 = 장 순서. (긴 제목, 레슨 이름에 붙는 짧은 제목)
TOPICS = {1: ("사람·관계", "사람"), 2: ("몸·건강", "건강"), 3: ("집·생활", "생활"), 4: ("음식", "음식"), 5: ("교통·장소", "장소"),
          6: ("학교·공부", "공부"), 7: ("일·회사", "일"), 8: ("돈·경제", "경제"), 9: ("자연·날씨", "자연"), 10: ("취미·문화", "문화"),
          11: ("사회·뉴스", "사회"), 12: ("마음·성격", "마음"), 13: ("생각·말", "생각"), 14: ("시간·수량·모양", "수량"),
          15: ("형용사", "형용사"), 16: ("동사", "동사"), 17: ("부사·접속·표현", "표현")}
MAX_WORDS, MAX_UNIT = 70, 8


def _even(xs, k):
    """xs를 k 덩어리로 고르게(앞 덩어리가 하나 더 많게)"""
    q, r = divmod(len(xs), k)
    out, i = [], 0
    for j in range(k):
        n = q + (1 if j < r else 0)
        out.append(xs[i:i + n])
        i += n
    return out


def assign(items, first_chapter):
    """items(원본 순서, topic 칸) → 장 목록 [{chapter, topic, long, short, words, units}]. 장 70단어 이하, 단원 8단어 이하로 고르게"""
    chs, ch = [], first_chapter
    for t in sorted({it["topic"] for it in items}):
        ws = [it for it in items if it["topic"] == t]
        parts = _even(ws, -(-len(ws) // MAX_WORDS))
        for k, part in enumerate(parts, 1):
            long = TOPICS[t][0] + (" %d" % k if len(parts) > 1 else "")
            chs.append({"chapter": ch, "topic": t, "long": long, "short": TOPICS[t][1], "words": part,
                        "units": _even(part, -(-len(part) // MAX_UNIT))})
            ch += 1
    return chs


if __name__ == "__main__":
    for lv in ("N3", "N2", "N1"):
        print(lv, len(pruned(lv)))
