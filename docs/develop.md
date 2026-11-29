# 개발 안내

[README](../README.md)에서 넘어온 자세한 내용이에요.

## 실행 방법

처음 한 번: `npm install`, `pip install -r requirements-dev.txt`

| 하고 싶은 일 | 명령 |
|---|---|
| 개발하면서 열어 보기 | `python3 tools/dev.py` → `http://127.0.0.1:8765/dev/` |
| 배포 파일 만들기 | `python3 build.py` → `dist/` 폴더를 그대로 웹에 올림 |
| 자동 배포 | `main`에 올리면 GitHub Actions가 시험·빌드 후 GitHub Pages에 배포(`.github/workflows/deploy.yml`). 처음 한 번 Settings → Pages → Source를 「GitHub Actions」로 |
| 단어 표에서 레슨 다시 만들기 | `python3 tools/make_lessons.py` (`data/words.csv`·`data/jlpt-n5.csv`·`data/examples.csv`를 고친 뒤) |
| 예문 후리가나 달기(개발 도구) | `node tools/furigana.mjs "毎朝六時に起きる。"` → `毎朝{まいあさ}六{ろく}時{じ}に起{お}きる。` (kuroshiro, 읽기는 사람이 확인) |
| 읽기 대조표 다시 만들기 | `pip download --no-deps jamdict-data`로 받은 `jamdict.db`로 `python3 tools/jmdict_subset.py jamdict.db` |
| 그림 시트에서 그림 다시 자르기 | `python3 tools/cut_sheets.py` |
| README 카드뉴스 다시 만들기 | `python3 tools/cards.py` → `docs/img/card-01.png`~`card-05.png`(1620×1000, 앱 화면을 예시 저장으로 찍어 씀) |
| README 숫자 확인 | `python3 tools/facts.py` (데이터에서 센 숫자, `tests/test_readme.py`가 README와 대조) |

### 단어 표 쓰는 법 (`data/words.csv`)

`jp` 칸의 한자 뒤에 `{읽기}`를 붙이면 후리가나가 돼요: `学生{がくせい}`, `行{い}きます`, `お土産{みやげ}`. 레슨에서 빼려면 `status`를 `hold`로 바꾸고 레슨을 다시 만들어요. 뜻은 달라도 헷갈리는 짝은 `twin` 칸에 같은 이름을 적으면 서로 오답 보기로 나오지 않아요.

### 예문 표 쓰는 법 (`data/examples.csv`)

`sentence_jp`의 빈칸은 `[[…]]`로 감싸고, 안은 그 단어의 `jp`와 똑같이 써요: `駅{えき}に[[行{い}きます]]。` `ko`는 문제 아래 뜻 힌트예요. 빈칸에 넣어도 말이 되는 다른 단어는 `avoid`에 `|`로 적으면 오답 보기에서 빠져요. 문제가 보이는 예문은 `status`를 `hold`로 바꾸고 레슨을 다시 만들어요.

## 시험

| 명령 | 확인하는 것 |
|---|---|
| `npm test` | 저장·연속 기록·XP·퀘스트·배지·상점·레슨 흐름·대사, 후리가나·발음, 화면 글자에 중국어가 남지 않음, 저장 키가 이 앱 것인지 |
| `python3 -m pytest tests -q` | 레슨 생성 규칙(가나 카드 자르기, 정답이 둘로 보이는 보기 막기, 단어 표 오류), 단어 표 읽기가 JMdict와 맞는지, JLPT 문법·한자·독해·청해 데이터, README 숫자·카드 |
| `python3 tests/content.py` | 모든 레슨 점검: 보기 4개·중복 없음, 정답이 둘로 보이는 보기 없음(헷갈리는 짝은 단어 표 `twin` 칸), 모든 단어가 한 번 이상 출제 |
| `python3 tests/build_test.py` | 배포 파일: 한 장 HTML, 크기, 오프라인, 장 파일 따로 받기, 출처 표시 |
| `python3 tests/flow.py` | 아이폰 3종·아이패드 세로/가로 화면 순회: 넘침·터치 크기·입력창 0개·후리가나·🔊·예문 빈칸·해치/리아 저장과 공존, 다코야키 가게(잠김/열림·하루 장사·이어 하기·업그레이드) |

실제 아이폰·아이패드 사파리에서 볼 것은 `docs/device-checklist.md`에 있어요.

## 폴더 구조

```
src/                화면·규칙 코드, src/img/ 유키·축제 의상·가게 그림(PNG)
data/words.csv      단어 표(가나 + 1~24과)
data/lessons/       회화 1~26장 · JLPT 101~124장 레슨 표(자동 생성)
data/items.js       축제 의상 표 (data/old-items.js: 옛 물건 값, 돌려주기용)
data/jlpt-n5*.csv/json  JLPT N5 단어(101~114장)·문법(115~117·120~121)·한자(118~119)·독해(122)·청해(123)·모의고사(124) 원본
vendor/jlpt/        JLPT N5 원본 목록(open-anki-jlpt-decks, MIT) · 정리 규칙 tools/jlpt_n5.py
vendor/kanji/       N5 한자 79자 읽기(kanji-data, MIT · KANJIDIC CC BY-SA 4.0)
vendor/jmdict/      읽기 대조표(JMdict 부분집합)
tools/              레슨 생성, 읽기 대조, 그림 자르기, 개발 서버, 아이콘, README 카드뉴스
docs/superpowers/   설계서와 작업 계획
docs/img/ref/       유키·축제 의상·가게 참고 그림 시트(사용자 제공)
docs/review/        단어 뜻 교차 검토 기록
```

## 알려진 한계

## 알려진 한계

- 단어 뜻·한국어 설명·예문은 Claude가 쓰고 별도 검토 에이전트가 교차 검토한 것이라(`docs/review/`, 예문은 일본어·한국어 두 관점), **원어민 검수 전**이에요. 읽기는 JMdict와 기계 대조했어요.
- 한글 소리 표기(「つ」=「츠」 등)는 근사치예요. 정확한 소리는 🔊로 들어 주세요.
- 🔊는 기기에 들어 있는 일본어 음성을 써서 기기마다 목소리가 달라요. 일본어 음성이 없는 기기에서는 다른 언어 음성으로 읽을 수 있어요.
- 회화 길의 동사는 「~ます」꼴 그대로 외워요(활용은 JLPT 탭 문법 장에서).
- 화면 시험은 Chromium으로 아이폰·아이패드 크기를 흉내 낸 것이라, 실제 사파리에서 다를 수 있어요.
