// 리아와 파이썬! — 앱 입구. 상태는 app = { save, screen, modal } 하나, 화면 전환은 show() 하나.
import { loadEx, store, migrate, takeRefund, renumberLessonId, SAVE_VER } from "./save.js";
import { rollDay } from "./rules.js";
import { ensureQuests } from "./quests.js";
import { say as pickLine } from "./say.js";
import { ITEMS } from "../data/items.js";
import { localDate, daysSince } from "./today.js";
import { finishLesson } from "./finish.js";
import { createPersist } from "./persist.js";
import { readResume, writeResume, clearResume, moveResumeId } from "./resume.js";
import { gateCompleted } from "./devgate.js";
import { trackOf, trackOfLesson, trackChapters, jlptOpen, learnedOf, nextInTrack, levelOf, levelOfLesson, firstLevel } from "./track.js";
import { N5_IDS, N4_IDS, N3_IDS, N2_IDS, N1_IDS } from "../data/jlpt.js";

const LEVEL_IDS = { N5: N5_IDS, N4: N4_IDS, N3: N3_IDS, N2: N2_IDS, N1: N1_IDS }; // 급수별 단어 id(N4 설계 §3-1, N3~N1 설계 §4)
import { readDevFlag, setDevMode, markDev, keysFor } from "./devmode.js";
import { createLessonData, chaptersForConcepts } from "./lessondata.js";
import { advancedState, advancedIds, isAdvancedId } from "./advanced.js";
import { loadDevChapters } from "./lessondev.js";
import { createSound } from "./sound.js";
import { speak } from "./speak.js";
import { toast } from "./ui/dom.js";
import { statusBar } from "./ui/nav.js";
import { installHintKind, isIOS, isInAppBrowser, INSTALL_HINT_KEY } from "./install.js";
import { openInstallSheet } from "./ui/installsheet.js";
import * as splash from "./ui/splash.js";
import * as home from "./ui/home.js";
import * as lesson from "./ui/lesson.js";
import * as done from "./ui/done.js";
import * as badges from "./ui/badges.js";
import * as closet from "./ui/closet.js";
import * as settings from "./ui/settings.js";
import * as shopScreen from "./ui/shop.js";
import * as jlpt from "./ui/jlpt.js";
import * as shopRules from "./shop/rules.js";

export const VERSION = "v0.1.0";
const SCREENS = { splash, home, lesson, done, badges, closet, settings, shop: shopScreen, jlpt };

// ---- 저장소 (사파리 사생활 보호 모드 등에서 localStorage 접근이 막혀도 앱은 돈다) ----
function pickStorage() {
  try {
    const s = window.localStorage;
    s.getItem("sanada-japanese.probe");
    return s;
  } catch {
    const m = new Map();
    return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) };
  }
}
const storage = pickStorage();
// 영구 저장 요청(v0.6.2 나): 앱을 열 때 + 첫 진도 저장 뒤. 던지지 않음
const requestPersist = createPersist();

// 레슨 목록과 장 가져오기(v0.3 작업 1). 배포판: build.py가 넣은 목록·장 파일 이름표 → 장은 열 때 받음.
// 개발판: 둘 다 없음 → data/lessons/chN.js를 전부 import(lessondev.js, 배포판에서는 빈 모듈).
async function initLessonData() {
  if (window.RIA_CHAPTER_FILES && window.RIA_LESSON_INDEX) {
    return createLessonData({ index: window.RIA_LESSON_INDEX, files: window.RIA_CHAPTER_FILES, base: location.href });
  }
  return createLessonData({ modules: await loadDevChapters() });
}

const app = {
  save: null, screen: null, params: null, modal: null,
  chapters: [], lessons: [],   // 레슨 목록(문제·카드 없음). 전체는 ctx.getLesson / getChapter. lessons는 본 과정만
  advanced: [],                // 심화 레슨 목록(v0.7, 선택 레슨)
  data: null,
  swChanged: false,      // 이 페이지를 다루던 서비스 작업자가 새 판으로 바뀜 → 장 파일 이름표가 옛것일 수 있음
  cleanup: null,
  greetOverride: null,   // 다음 홈 인사 한 번: "welcome_back" | "streak_broken"
  lastLine: {},          // 대사 상황별 직전 줄 번호
  storeFailedShown: false,
};

const sound = createSound(() => app.save && app.save.settings && app.save.settings.sound !== false);

// ---- 날 넘김: 앱을 열 때, 다시 보일 때 ----
function dayStart() {
  const today = localDate();
  let s = app.save;
  const before = JSON.stringify(s);
  const r = rollDay(s, today);
  s = r.save;
  const away = daysSince(app.save.last_active_at);
  if (away != null && away >= 3) app.greetOverride = "welcome_back";
  else if (r.broke) app.greetOverride = "streak_broken";
  if (r.usedFreezes > 0) toast(`보호권 ${r.usedFreezes}장을 써서 연속 기록을 지켰어요.`);
  s = ensureQuests(s, today);
  if (JSON.stringify(s) !== before) commit(s);
  else app.save = s;
}

// ---- 저장 ----
/** 옛 물건 값을 돌려줬으면(축제 의상으로 바뀜) 한 번 알리고 표시를 지운다. 앱 시작·저장 가져오기·개발자 모드 전환 뒤 */
function noticeRefund() {
  const { save, refund } = takeRefund(app.save);
  if (!refund) return;
  commit(save);
  toast(`보관함이 축제 의상으로 바뀌었어요. 가지고 있던 물건 값 ${refund}엔을 돌려드렸어요.`, "", 8000); // 긴 안내라 더 오래
}

function commit(next) {
  next = markDev(next, app.dev); // 가져온 저장에 개발자 표시가 섞이거나 빠지지 않게
  app.save = next;
  const ok = store(storage, next, keysFor(app.dev).save);
  if (!ok && !app.storeFailedShown) {
    app.storeFailedShown = true;
    toast("저장하지 못했어요. 브라우저 저장 공간이 꽉 찼거나 막혀 있어요. 설정에서 저장 파일을 내보내 두면 안전해요.", "warn");
  }
  if (ok) app.storeFailedShown = false;
  // 화면에 있는 상태 줄(연속 기록·바이트·XP)을 새 값으로
  const bar = document.querySelector("#app .status");
  if (bar) {
    const t = document.createElement("template");
    t.innerHTML = statusBar(next).trim();
    bar.replaceWith(t.content.firstElementChild);
  }
  return ok;
}

// ---- 화면 전환 ----
function show(name, params = {}) {
  if (typeof app.cleanup === "function") { try { app.cleanup(); } catch (e) { console.error(e); } }
  app.cleanup = null;
  app.screen = name;
  app.params = params;
  if (name === "lesson" && params.id && levelOfLesson(params.id)) app.jlptLevel = levelOfLesson(params.id); // 끝나고 돌아오면 그 급수 화면
  const root = document.getElementById("app");
  root.innerHTML = "";
  root.dataset.screen = name;
  document.body.dataset.screen = name;
  window.scrollTo(0, 0);
  const out = SCREENS[name].render(root, ctx, params);
  if (typeof out === "function") app.cleanup = out;
  const h = root.querySelector("h1, [data-autofocus]");
  if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
}

// ---- 레슨 길 ----
/** 그 레슨이 속한 길의 레슨 목록(회화 1~26장 / JLPT 101장~). 열림 순서는 길 안에서만 따진다 */
function trackLessons(track) { return app.lessons.filter((l) => trackOf(l.chapter) === track); }
/** 급수 레슨(N5 = 1xx장, N4 = 2xx장) */
function levelLessons(lv) { return app.lessons.filter((l) => levelOf(l.chapter) === lv); }
/** 레슨이 있는 급수(N5, N4 …) */
function jlptLevels() { return Object.keys(LEVEL_IDS).filter((lv) => levelLessons(lv).length); }
/** 보고 있는 급수: 고른 적 없으면 안 끝낸 레슨이 있는 가장 낮은 급수 */
function jlptLevelNow() {
  const lv = jlptLevels();
  if (app.jlptLevel && lv.includes(app.jlptLevel)) return app.jlptLevel;
  return firstLevel(Object.fromEntries(lv.map((x) => [x, levelLessons(x)])), app.save.completed_lessons);
}
/** 레슨이 속한 길: 회화 길, 또는 그 레슨의 급수 길 */
function pathLessons(id) { const lv = levelOfLesson(id); return lv ? levelLessons(lv) : trackLessons("talk"); }
function lessonById(id) { return app.lessons.find((l) => l.id === id) || app.advanced.find((l) => l.id === id); }
function lessonState(id) {
  const s = app.save;
  // 심화(v0.7): 장 평가를 끝내면 열림. 지금 레슨 계산(아래)은 본 과정 lessons만 본다
  if (isAdvancedId(id)) return advancedState(app.chapters, s, id) || "locked";
  const ls = pathLessons(id);
  const i = ls.findIndex((l) => l.id === id);
  if (i < 0) return "locked";
  if (s.completed_lessons.includes(id)) return s.grading_results[id] && s.grading_results[id].perfect ? "perfect" : "done";
  if (i === 0 ? trackOfLesson(id) === "talk" || jlptIsOpen() : gateDone().includes(ls[i - 1].id)) return "open";
  return "locked";
}
/** 잠금 판정용 완료 목록(개발자 모드면 본 과정 전부) */
function gateDone() { return gateCompleted(app.save, app.chapters); }
/** JLPT 탭 열림: 가나 두 장 평가(개발자 모드면 gateDone이 이미 모두 끝낸 것으로 봄) */
function jlptIsOpen() { return jlptOpen(examIds(), gateDone()); }
/** 길마다 「이어서 배우기」: 회화는 저장된 current_lesson, JLPT는 저장 없이 열려 있고 안 끝낸 첫 레슨 */
function currentLessonId(track = "talk", level = null) {
  const s = app.save;
  const ls = track === "jlpt" ? levelLessons(level || jlptLevelNow()) : trackLessons(track);
  const cur = track === "talk" && ls.find((l) => l.id === s.current_lesson);
  if (cur && lessonState(cur.id) === "open") return cur.id;
  const next = ls.find((l) => lessonState(l.id) === "open");
  return next ? next.id : (ls.length ? ls[ls.length - 1].id : null);
}

function itemName() {
  const o = ITEMS.find((x) => x.id === app.save.item);
  return o && o.id !== "none" ? `${o.ko} · ${o.jp}` : "";
}

/** 대사 고르기: 상황별 직전 줄을 따로 기억(C17) */
function say(situation, vars = {}) {
  const v = { name: app.save.settings.name, streak: app.save.streak.days || undefined, item: itemName(), ...vars };
  const r = pickLine(situation, v, Math.random, app.lastLine[situation] ?? null);
  app.lastLine[situation] = r.index;
  return r;
}

/** 장 번호 → 그 장 평가 레슨 id */
function examIds() {
  // 회화 장만: 가게 열림·손님 대사 범위·JLPT 탭 열림(가나 1·2장)이 쓴다. JLPT 평가는 세지 않는다
  return Object.fromEntries(trackChapters(app.chapters, "talk").map((c) => [c.id, (c.lessons.find((l) => l.isExam) || {}).id]).filter(([, id]) => id));
}

function finish(info) {
  let nextLessonId = null, nextChapter = null;
  if (info.mode !== "review") {
    // JLPT 레슨이면 null: 회화 「이어서 배우기」(current_lesson)는 그대로
    ({ nextLessonId = null, nextChapter = null } = nextInTrack(trackLessons("talk"), app.save.completed_lessons, info.lesson.id) || {});
  }
  const firstEver = info.mode !== "review" && app.save.completed_lessons.length === 0;
  const { save, result } = finishLesson(app.save, { ...info, nextLessonId, nextChapter, advancedIds: advancedIds(app.chapters),
    examIds: examIds() }, new Date());
  commit(save);
  if (firstEver) {
    requestPersist();
    app.installHintPending = true;
  }
  return result;
}

// ---- 홈 화면에 추가 안내 (표시 여부는 저장과 따로 둔 칸에) ----
function installShown() {
  try { return localStorage.getItem(INSTALL_HINT_KEY) === "1"; } catch { return false; }
}
function isStandalone() {
  try { return navigator.standalone === true || matchMedia("(display-mode: standalone)").matches; } catch { return false; }
}
/** 설정 단추: 언제든 열기(앱 안 브라우저면 사파리로 열라는 안내) */
function showInstallSheet(kind) {
  const ua = navigator.userAgent;
  const k = kind || (isIOS(ua, navigator.maxTouchPoints) && isInAppBrowser(ua) ? "inapp" : "safari");
  return openInstallSheet({ item: app.save.item, kind: k });
}
/** 첫 레슨 완료 화면이 끝난 뒤 한 번만 */
async function afterDone() {
  if (!app.installHintPending) return;
  app.installHintPending = false;
  const kind = installHintKind({ ua: navigator.userAgent, maxTouchPoints: navigator.maxTouchPoints, standalone: isStandalone(), shown: installShown() });
  if (!kind) return;
  try { localStorage.setItem(INSTALL_HINT_KEY, "1"); } catch { /* 못 남겨도 안내는 보임 */ }
  await showInstallSheet(kind);
}

// 하던 레슨 기록(v0.6.2 다): 본 저장과 따로 한 칸. 없는 레슨·24시간 지난 기록은 읽을 때 지운다
const resume = {
  read: () => readResume(storage, { now: Date.now(), exists: (id) => !!lessonById(id) }, keysFor(app.dev).resume),
  write: (rec) => writeResume(storage, rec, keysFor(app.dev).resume),
  clear: () => clearResume(storage, keysFor(app.dev).resume),
};

const ctx = {
  app, resume,
  afterDone, showInstallSheet,
  version: VERSION,
  get save() { return app.save; },
  commit, show, say, sound, toast, finish,
  // chapters·lessons = 회화 길(홈·완료·설정·배지가 쓰던 그대로). JLPT 길은 jlpt*로 따로
  get chapters() { return trackChapters(app.chapters, "talk"); },
  get lessons() { return trackLessons("talk"); },
  // JLPT: 보고 있는 급수의 장·레슨(jlpt 화면). 급수를 콕 집을 때는 level*
  get jlptChapters() { return ctx.levelChapters(jlptLevelNow()); },
  get jlptLessons() { return levelLessons(jlptLevelNow()); },
  get allJlptLessons() { return trackLessons("jlpt"); },  // 배지 화면: 모든 급수 합
  jlptOpen: () => jlptIsOpen(),
  get jlptLevel() { return jlptLevelNow(); },
  setJlptLevel(lv) { if (jlptLevels().includes(lv)) app.jlptLevel = lv; },
  jlptLevels,
  levelChapters: (lv) => trackChapters(app.chapters, "jlpt").filter((c) => levelOf(c.id) === lv),
  levelLessons,
  levelTotal: (lv) => (LEVEL_IDS[lv] || []).length,
  levelLearned: (lv) => learnedOf(LEVEL_IDS[lv] || [], app.lessons, app.save.completed_lessons),
  trackOf, trackOfLesson, levelOfLesson,
  get advanced() { return app.advanced; },
  advancedIds: () => advancedIds(app.chapters),
  lessonById,
  getLesson: (id) => (app.data ? app.data.getLesson(id) : Promise.resolve(null)),
  getChapter: (n) => app.data.getChapter(n),
  chaptersForConcepts: (concepts) => chaptersForConcepts(app.chapters, concepts, app.save.completed_lessons),
  swChanged: () => app.swChanged,
  get chapterFiles() { return app.data ? app.data.fileList() : []; },
  lessonState, currentLessonId, gateDone,
  isDev: () => app.dev,
  /** 개발자 모드 켜기·끄기: 저장 칸을 바꿔 읽고 오늘 기록을 맞춘다 */
  setDev(on) { app.dev = !!on; app.save = setDevMode(storage, app.dev).save; dayStart(); noticeRefund(); },
  noticeRefund,
  examIds,
  shopRules, // 시험 도구가 가게 손님 정답을 계산할 때(window.__ria.ctx.shopRules)
  today: () => localDate(),
  dayStart,
  takeGreeting() { const g = app.greetOverride; app.greetOverride = null; return g; },
  migrate,
};

async function boot() {
  const root = document.getElementById("app");
  app.dev = readDevFlag(storage);
  const { save, readFailed, oldVer } = loadEx(storage, keysFor(app.dev).save);
  if (oldVer < 3) moveResumeId(storage, renumberLessonId, keysFor(app.dev).resume); // 저장과 같이 120-n → 124-n
  app.save = markDev(save, app.dev);
  if (oldVer < SAVE_VER) commit(app.save); // 판 올림은 바로 저장 — 같은 날 다시 열 때 하던 레슨 기록을 또 옮기지 않게
  if (readFailed) toast("저장 기록을 읽지 못해 처음부터 시작해요. 브라우저 저장 설정을 확인해 주세요.", "warn");
  requestPersist();
  try {
    // 처음 설치(작업자 없음 → 생김)는 새 판이 아님. 다루던 작업자가 바뀔 때만
    const sw = navigator.serviceWorker;
    if (sw && sw.controller) sw.addEventListener("controllerchange", () => { app.swChanged = true; });
  } catch { /* 지원 안 함 */ }
  try {
    app.data = await initLessonData();
    app.chapters = app.data.index;
  } catch (e) {
    console.error(e);
    app.chapters = [];
  }
  app.lessons = app.chapters.flatMap((c) => c.lessons);
  app.advanced = app.chapters.flatMap((c) => c.advanced || []);
  if (app.lessons.length) resume.read();   // 낡은 기록 치우기(레슨 목록을 못 받았으면 건드리지 않음)
  dayStart();
  show("splash");
  noticeRefund();
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState !== "visible") return;
    const before = app.save.quests.date + "|" + app.save.streak.lastGoalDate;
    dayStart();
    const after = app.save.quests.date + "|" + app.save.streak.lastGoalDate;
    if (["home", "jlpt"].includes(app.screen) && (before !== after || app.greetOverride)) show(app.screen); // 상태 줄·인사를 새 날짜로
  });
  // 🔊 발음 단추(dom.js sayBtn): 어느 화면이든 data-say를 기기 음성으로 읽는다
  document.addEventListener("click", (e) => {
    const b = e.target.closest && e.target.closest("[data-say]");
    if (b) speak(b.dataset.say);
  });
  root.removeAttribute("aria-busy");
  // 시험 도구가 상태를 볼 수 있게
  window.__ria = { app, ctx };
}

boot().catch((e) => {
  console.error(e);
  const root = document.getElementById("app");
  if (root) root.innerHTML = `<p class="fatal">앱을 여는 데 실패했어요. 페이지를 새로 고쳐 주세요.</p>`;
});
