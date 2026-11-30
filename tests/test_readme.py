"""README·카드뉴스가 데이터와 어긋나지 않게(2026-11-30 README 손질). 숫자는 tools/facts.py가 데이터에서 센다."""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def test_facts_from_data():
    from facts import facts
    f = facts()
    assert f["talk_lessons"] == 90 and f["talk_chapters"] == 26
    assert f["n5_words"] == 673 and f["grammar"] == 30 and f["kanji"] == 79
    assert f["reading"] == 12 and f["listening"] == 20 and f["mock"] == 3
    assert f["jlpt_lessons"] == 170 and f["badges"] == 11 and f["outfits"] == 15
    assert f["n4_words"] == 628 and f["n4_chapters"] == 26 and f["n4_grammar"] == 30 and f["n4_kanji"] == 166
    assert f["n4_reading"] == 12 and f["n4_listening"] == 20 and f["n4_mock"] == 3


def test_readme_numbers_match_data():
    from facts import facts, readme_phrases
    text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    missing = [p for p in readme_phrases(facts()) if p not in text]
    assert not missing, missing


def test_readme_cards():
    text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    for n in range(1, 6):
        name = "card-%02d.png" % n
        assert "docs/img/" + name in text, name
        with Image.open(os.path.join(ROOT, "docs", "img", name)) as im:
            assert im.size == (1620, 1000), (name, im.size)
