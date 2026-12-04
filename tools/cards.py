#!/usr/bin/env python3
"""README 첫머리 가로형 카드뉴스 5장(1620×1000)을 만든다 → docs/img/card-01.png ~ card-05.png

    python3 tools/cards.py

하는 일: 예시 저장(진도가 쌓인 학습자)으로 앱 화면을 찍고(tests/flow.py의 App), 유키 원본 시트에서 큰 그림을 자르고
(tools/cut_sheets.py), 카드 HTML을 Playwright로 그린다. 숫자는 tools/facts.py가 데이터에서 센다.
배치·색은 「리아와 파이썬」 README 카드(docs/img/card-0N.png)를 따른다.
"""
import base64
import io
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]

import cut_sheets  # noqa: E402
from facts import facts  # noqa: E402
import flow  # noqa: E402

OUT = os.path.join(ROOT, "docs", "img")
W, H = 1620, 1000


def showcase_save():
    """카드용 예시 저장: 회화 14장·JLPT 8장까지 끝냄, 23일 연속, 덴진 마쓰리 의상"""
    return {"saveVer": 3, "completed_lessons": flow._lesson_ids(range(1, 15)) + flow._lesson_ids(range(101, 109)),
            "current_lesson": "15-1", "current_chapter": 15, "xp": 1650, "bytes": 860,
            "streak": {"days": 23, "best": 23, "lastGoalDate": flow.today(1), "todayDate": flow.today(0), "todayXp": 15},
            "items": ["none", "tenjin", "gion", "awaodori", "tanabata"], "item": "tenjin",
            "stats": {"lessons": 140, "perfect": 61, "review_items": 230},
            "shop": {"v": 1, "day": 8, "money": 540, "upgrades": [], "stories": ["story-01", "story-02"],
                     "xpToday": {"date": None, "n": 0}, "run": None}}


def shots(tmp):
    """앱 화면 6장(아이폰 17) → {이름: 파일}"""
    out = {}
    fake_tts = ("Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: { cancel() {}, speak() {} } }); "
                "window.SpeechSynthesisUtterance = function (t) { this.text = t; };")

    def snap(a, name):
        a.js("() => document.querySelectorAll('.toast').forEach((t) => t.remove())")  # 안내 알림이 화면을 덮지 않게
        a.page.wait_for_timeout(250)
        out[name] = os.path.join(tmp, name + ".png")
        a.page.screenshot(path=out[name])

    with flow.App("iPhone 17", save=showcase_save(), init=fake_tts) as a:
        a.start()
        a.js("() => { window.scrollTo(0, 0); document.querySelectorAll('main, .screen').forEach((e) => { e.scrollTop = 0; }); }")
        snap(a, "home")
        a.page.click("#shop")
        a.js("() => { const c = window.__ria.ctx; c.commit({ ...c.save, shop: c.shopRules.startRun(c.save.shop, { date: c.today(), doneCh: 14 }) }); c.show('shop', { view: 'day' }); }")
        flow._shop_answer(a)  # 인사 → 주문 화면
        snap(a, "shop")
        a.js("() => window.__ria.ctx.show('lesson', { id: '15-1' })")
        a.page.wait_for_selector(".card-view")
        snap(a, "card")
        a.js("() => window.__ria.ctx.show('jlpt')")
        a.page.wait_for_selector(".screen.jlpt")
        snap(a, "jlpt")
        a.js("() => window.__ria.ctx.show('closet')")
        a.page.wait_for_selector(".screen.closet")
        snap(a, "closet")
    with flow.App("iPhone 17", save=showcase_save(), init=fake_tts) as a:
        a.start()
        flow._to_settings(a)
        a.page.click("#dev")  # 개발자 모드: 청해 23장까지 열어 찍기만(이 저장은 버림)
        flow._play_to_item(a, "123-1", 0)
        a.page.click("details.listen-text summary")
        snap(a, "listen")
    return out


def yuki(pose, size=760):
    """유키 시트에서 투명 배경 큰 그림(png data URL)"""
    cut_sheets.SIZE = size
    im = cut_sheets.cut(cut_sheets.load("yuki-sheet.jpg"), cut_sheets.YUKI[pose])
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def url(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


CSS = """
* { box-sizing: border-box; margin: 0; }
body { width: %dpx; height: %dpx; font-family: "Noto Sans CJK KR", "Noto Sans CJK JP", sans-serif; color: #22304A; overflow: hidden; }
.card { position: relative; width: 100%%; height: 100%%; padding: 70px 90px; background: #FBF6EE; }
.dark { background: #1F2B3D; color: #FFFDF8; } .green { background: #12756D; color: #FFFDF8; }
.brand { font-size: 31px; font-weight: 900; letter-spacing: -.5px; } .brand b { color: #F2B90C; }
.page { position: absolute; top: 66px; right: 90px; font: 400 29px/1 "DejaVu Sans Mono", monospace; color: #6B7385; letter-spacing: 2px; }
.dark .page, .green .page { color: #C9D2DD; }
.eyebrow { margin-top: 80px; font-size: 34px; font-weight: 700; color: #12756D; }
.dark .eyebrow, .green .eyebrow { color: #FFD43B; }
h1 { margin-top: 26px; font-size: 92px; line-height: 1.06; font-weight: 900; letter-spacing: -3px; white-space: pre-line; }
.sub { margin-top: 34px; font-size: 32px; line-height: 1.55; color: #4C5568; white-space: pre-line; }
.dark .sub, .green .sub { color: #E8EDF2; }
.pill { position: absolute; left: 90px; bottom: 70px; padding: 18px 30px; border-radius: 40px; background: #FFD43B; font-size: 33px; font-weight: 900; }
.phone { position: absolute; width: 380px; border: 12px solid #22304A; border-radius: 52px; overflow: hidden; background: #22304A;
  box-shadow: 0 30px 60px rgba(31,43,61,.22); }
.dark .phone { border-color: #0E1622; }
.phone img { display: block; width: 100%%; }
.tag { position: absolute; z-index: 2; padding: 10px 24px; border-radius: 30px; background: #FFD43B; color: #22304A; font-size: 26px; font-weight: 900; transform: translate(-50%%, -50%%); white-space: nowrap; }
.yuki { position: absolute; }
.stats { position: absolute; left: 90px; bottom: 150px; display: flex; gap: 18px; }
.stat { width: 282px; padding: 26px 28px; border-radius: 26px; background: #1F2B3D; color: #FFFDF8; }
.stat b { display: block; font-size: 60px; line-height: 1; color: #FFD43B; font-weight: 900; }
.stat span { display: block; margin-top: 12px; font-size: 25px; font-weight: 700; }
.box { position: absolute; left: 90px; bottom: 210px; padding: 22px 32px; border-radius: 22px; background: #FFD43B; color: #22304A;
  font: 700 34px/1.4 "DejaVu Sans Mono", monospace; }
.how { position: absolute; left: 90px; bottom: 70px; font-size: 27px; line-height: 1.6; color: #E8EDF2; }
.how b { color: #FFFDF8; font-size: 29px; }
.frame { position: absolute; right: 90px; top: 160px; width: 560px; height: 660px; border-radius: 36px; background: #FBF6EE; }
""" % (W, H)


def card(n, body, cls=""):
    return ('<!doctype html><meta charset="utf-8"><style>%s</style><div class="card %s">'
            '<p class="brand">사나다 일본어<b>!</b></p><p class="page">%02d / 05</p>%s</div>') % (CSS, cls, n, body)


def phone(src, left, top, width=380, tag=None):
    t = '<p class="tag" style="left:%dpx;top:%dpx">%s</p>' % (left + width // 2 + 12, top, tag) if tag else ""
    return t + '<div class="phone" style="left:%dpx;top:%dpx;width:%dpx"><img src="%s"></div>' % (left, top, width, url(src))


def cards(s, f):
    k = "{:,}".format
    return [
        card(1, """<p class="eyebrow">하루 한 레슨, 짧고 가볍게</p><h1>하루 10분,
카드로 배우는
일본어</h1><p class="sub">타자 없이 휴대폰 브라우저에서
가나부터 JLPT N1까지</p><p class="pill">무료 · 회원가입 없음</p>
<img class="yuki" src="%s" style="left:610px;top:380px;width:500px">%s""" % (yuki("smile"), phone(s["home"], 1150, 150))),
        card(2, """<p class="eyebrow">회화 %d장 · 누르기만 해요</p><h1>눌러서 고르면
입에 붙어요</h1><p class="sub">새 단어 카드 → 뜻 고르기 → 순서 맞추기 → 예문 빈칸
🔊로 발음 듣기, 한자에는 후리가나</p>
<div class="stats"><p class="stat"><b>%d자</b><span>히라가나·가타카나</span></p><p class="stat"><b>%s개</b><span>1~24과 단어</span></p>
<p class="stat"><b>%d개</b><span>레슨 (장 평가 포함)</span></p></div>%s""" % (
            f["talk_chapters"], f["kana"], k(f["talk_words"]), f["talk_lessons"], phone(s["card"], 1130, 150))),
        card(3, """<p class="eyebrow">JLPT 탭 · N5 → N1</p><h1>JLPT N5부터 N1까지
앱 하나로</h1><p class="sub">단어 %d개 · 문법 %d항목 · 한자 %d자
독해 %d편 · 청해 %d문제 · 모의고사 %d회
N4·N3·N2·N1까지 단어 %s개 · 한자 %s자</p>%s%s""" % (
            f["n5_words"], f["grammar"], f["kanji"], f["reading"], f["listening"], f["mock"],
            k(f["n4_words"] + f["n3_words"] + f["n2_words"] + f["n1_words"]), k(f["n4_kanji"] + f["n3_kanji"] + f["n2_kanji"] + f["n1_kanji"]),
            phone(s["jlpt"], 760, 170, 360, "N5 학습 길"), phone(s["listen"], 1170, 170, 360, "청해 · 대화 듣기")), "dark"),
        card(4, """<p class="eyebrow">다코야키 가게 · 축제 의상</p><h1>배운 말로
가게를 열어요</h1><p class="sub">손님을 인사·주문 카드로 맞이하고
번 엔으로 지역 축제 의상 %d벌을 사요
배지 %d개 · 일일 퀘스트 · 연속 기록</p>%s%s""" % (
            f["outfits"], f["badges"], phone(s["shop"], 760, 170, 360, "유키의 다코야키 가게"),
            phone(s["closet"], 1170, 170, 360, "축제 의상 %d벌" % f["outfits"]))),
        card(5, """<p class="eyebrow">지금 바로</p><h1>오늘 첫 글자,
あ부터 시작해요</h1><p class="sub">무료 · 회원가입 없음 · 오프라인에서도</p>
<p class="box">fullcharge13.github.io/<br>Learning-Japanese</p>
<p class="how"><b>아이폰에 앱처럼 두기</b><br>사파리로 열기 → 공유 → 「홈 화면에 추가」</p>
<div class="frame"></div><img class="yuki" src="%s" style="right:120px;top:190px;width:500px">""" % yuki("cheer"), "green"),
    ]


def main():
    f = facts()
    with tempfile.TemporaryDirectory() as tmp:
        s = shots(tmp)
        page = flow.env()["browser"].new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for i, html in enumerate(cards(s, f), 1):
            page.set_content(html)
            page.wait_for_timeout(300)
            path = os.path.join(OUT, "card-%02d.png" % i)
            page.screenshot(path=path)
            print("card", path)
        page.close()


if __name__ == "__main__":
    main()
