# 사나다 일본어 v0.1.0

사나다 유키 선생님과 하루 5~10분, 휴대폰 브라우저에서 **카드만 눌러서** 일본어를 가나부터 JLPT N5까지 배우는 무료 학습 웹앱이에요. 타자 없이 고르고 맞추기만 하고, 🔊 단추로 발음을 들어요.

**▶ [앱 바로 열기](https://fullcharge13.github.io/Learning-Japanese/)** · 무료 · 회원가입 없음 · 오프라인에서도

<p align="center"><img src="docs/img/card-01.png" alt="카드 1: 하루 10분, 카드로 배우는 일본어 — 홈 화면과 유키 선생님" width="100%"></p>
<p align="center"><img src="docs/img/card-02.png" alt="카드 2: 눌러서 고르면 입에 붙어요 — 가나 138자 · 1~24과 단어 309개 · 레슨 90개" width="49%"> <img src="docs/img/card-03.png" alt="카드 3: JLPT N5를 앱 하나로 — 단어 673 · 문법 30 · 한자 79 · 독해 · 청해 · 모의고사" width="49%"><br><img src="docs/img/card-04.png" alt="카드 4: 배운 말로 가게를 열어요 — 다코야키 가게와 축제 의상 15벌" width="49%"> <img src="docs/img/card-05.png" alt="카드 5: 오늘 첫 글자, あ부터 — 주소와 홈 화면에 추가 방법" width="49%"></p>

## 한눈에 보기

- **회화 길**: 히라가나·가타카나 138자 + 1~24과 주제 단어 309개 · 26장 · 레슨 90개(장 평가 포함)
- **JLPT 탭**: N5 단어 673개 · 문법 30항목 · 한자 79자 · 독해 12편 · 청해 20문제 · 모의고사 3회 · 24장 · JLPT 레슨 170개
- **놀며 익히기**: 유키의 오사카 다코야키 가게 · 축제 의상 15벌 보관함
- **꾸준히**: XP · 하루 목표와 연속 기록 · 일일 퀘스트 · 배지 11개
- **서버 없음**: 진도는 그 기기 안에만 저장되고, 한 번 열면 오프라인에서도 돼요.
- **판**: v0.1.0 (설정 화면 맨 아래 「크레딧 · 라이선스」의 판 번호)

## 배우는 것

**회화 길** (학습 탭): 히라가나 · 가타카나 → 1과 장소 묻기부터 24과 못 하는 것까지, NHK 『일본말 첫걸음』 1~24과 순서

한 레슨은 새 단어 카드 → 뜻 고르기 · 일본어 고르기 → 가나 카드 순서 맞추기 → 예문 빈칸 → 틀린 문제 다시 풀기 순서예요. 한자에는 후리가나가 붙고, 로마자는 쓰지 않아요.

**JLPT 길** (JLPT 탭, 가나를 끝내면 열려요): N5 단어 1~14장 → 문법 15~17 · 20~21장 → 한자 18~19장 → 독해 22장 → 청해 23장(두 목소리 대화 듣기) → 모의고사 24장. 회화 길과 겹치는 단어는 같은 단어로 이어져 복습 기록을 같이 써요. N4~N1은 준비 중이에요.

## 배운 걸로 놀기

| 공간 | 하는 일 |
|---|---|
| 🐙 유키의 오사카 다코야키 가게 | 하루 손님 6명(최대 8명)을 인사·주문 카드로 맞이하고, 번 돈으로 메뉴·철판·장식을 들여요. 손님 말은 끝낸 장의 말로만 나오고, 장사한 날이 쌓이면 「가게 일기」 이야기 컷이 풀려요 |
| 👘 보관함 | 엔으로 지역 축제 의상을 사서 유키 선생님에게 입혀요. 축제 의상 15벌, 30일 연속 보상은 아오모리 네부타 |
| 🏅 배지 · 퀘스트 | 배지 11개, 매일 바뀌는 퀘스트 3개와 보물 상자 |

## 시작하기

1. 휴대폰에서 **[앱 열기](https://fullcharge13.github.io/Learning-Japanese/)**
2. 앱처럼 두기: 아이폰은 사파리 → 공유 → 「홈 화면에 추가」, 안드로이드는 크롬 메뉴(⋮) → 「홈 화면에 추가」
3. 진도는 그 휴대폰에만 저장되니, 기기를 바꾸기 전에는 설정의 「저장 내보내기」로 옮겨요.

## 개발자용

이 저장소는 앱의 **소스 코드**예요. 자주 쓰는 명령:

```sh
npm install                      # 처음 한 번: 개발 도구 받기
python3 tools/dev.py             # 개발하면서 열어 보기 (http://127.0.0.1:8765/dev/)
python3 tools/make_lessons.py    # 단어·문법 표에서 레슨 다시 만들기
python3 build.py                 # 배포 파일(dist/) 만들기
npm test                         # 단위 시험
```

실행 방법 전체 · 시험 도구 · 폴더 구조 · 알려진 한계는 [개발 안내](docs/develop.md)에, 실기기 점검표는 `docs/device-checklist.md`에 있어요. README 카드뉴스는 `python3 tools/cards.py`로 다시 만들어요.

## 출처와 독창성

- **사나다 유키 선생님**은 이 앱을 위해 새로 만든 캐릭터예요. 유키·축제 의상·가게 그림은 사용자가 준 그림 시트(`docs/img/ref/`)를 잘라 썼어요.
- **진도 참고**: NHK WORLD-JAPAN 『일본말 첫걸음』 1~24과의 **순서와 주제만** 참고했어요. 교재의 단어 목록·대화·예문·제목은 옮기지 않았어요. 이 앱은 NHK와 관련이 없어요.
- **단어·예문·문법·독해·청해**는 이 앱을 위해 새로 썼어요(CC BY-SA 4.0, `data/LICENSE-data.md`).
- **읽기 대조**: [JMdict](https://www.edrdg.org/jmdict/j_jmdict.html)(EDRDG, CC BY-SA 4.0). 사전 뜻은 쓰지 않고 읽기 확인에만 써요.
- **JLPT 급수 목록**: [open-anki-jlpt-decks](https://github.com/jamsinclair/open-anki-jlpt-decks)(MIT) · 원본 tanos.co.uk(Jonathan Waller, CC BY). 단어·읽기·급수만 쓰고 한국어 뜻은 새로 썼어요. JLPT는 공식 단어 목록이 없어 비공식 추정 목록이에요.
- **한자 읽기**: KANJIDIC(EDRDG, CC BY-SA 4.0) via [kanji-data](https://github.com/davidluzgouveia/kanji-data)(MIT). 한국어 훈음은 새로 썼어요. 문법 순서 참고: typed-japanese(MIT, 내용은 옮기지 않음).
- **개발 도구**(앱에는 안 들어감): [kuroshiro](https://github.com/hexenq/kuroshiro)(MIT, 예문 후리가나), [yomiyasu](https://github.com/nanaism/yomiyasu)(MIT, 번역투 점검 목록 참고).
- 짧은 레슨 · 연속 기록 · 퀘스트라는 학습 방식만 듀오링고를 참고했고, 이름 · 로고 · 캐릭터는 쓰지 않아요.
- 바탕은 [해치와 한국어](https://github.com/Fullcharge13/Learning-Korean)(그 바탕은 [리아와 파이썬](https://github.com/Fullcharge13/Learning-Python))이에요. **코드**: MIT (`LICENSE`).
