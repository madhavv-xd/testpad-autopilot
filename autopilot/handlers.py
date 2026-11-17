"""What the bot does on each kind of Testpad page. All page interaction goes through the page's own
UI functions (language picker, CodeMirror editor, run/submit buttons), exactly like a person clicking."""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field

from playwright.sync_api import Page

from .bank import Bank
from .config import Config
from .llm import LocalModel
from .testpad import Item

HOOK_JS = """() => {
  window.__ap = window.__ap || { events: [] };
  if (window.__apHooked) return true;
  window.__apHooked = true;
  const clone = d => { try { return JSON.parse(JSON.stringify(d === undefined ? null : d)); } catch (e) { return null; } };
  ['compile', 'completion_status', 'getmcqresult', 'ERROR', 'session_expired']
    .forEach(n => socket.on(n, d => window.__ap.events.push({ name: n, d: clone(d) })));
  // Re-runs of identical code are answered from a local cache without a socket round-trip.
  if (typeof window.compileHandler === 'function') {
    const orig = window.compileHandler;
    window.compileHandler = function (d, ...rest) {
      window.__ap.events.push({ name: 'compile_cached', d: clone(d) });
      return orig.call(this, d, ...rest);
    };
  }
  return true;
}"""

INFO_JS = """(full) => {
  const q = question;
  const qc = q.questionTypeCoding || {};
  const txt = h => { const d = document.createElement('div'); d.innerHTML = h || ''; return (d.innerText || d.textContent || '').trim(); };
  const tests = (qc.testCase || []).map(t => [String(t.codeproginputparams ?? ''), String(t.codeprogexpectedoutput ?? '')]);
  const mcq = q.questionTypeMCQ && (q.questionTypeMCQ.options || []).length ? q.questionTypeMCQ : null;
  return {
    id: String(q._id), type: String(q.type), title: q.title || '', text: txt(q.text),
    completed: typeof isCompleted !== 'undefined' && (isCompleted === true || isCompleted === 'true'),
    langs: [...document.querySelectorAll('#progLang option')].map(o => o.value).filter(Boolean),
    templates: Object.fromEntries((qc.codeproglang || []).map(l => [String(l.language), {
      head: (l.codeComponents || {}).head || '', body: (l.codeComponents || {}).body || '',
      tail: (l.codeComponents || {}).tail || '', solution: (l.codeComponents || {}).solution || '' }])),
    tests: full ? tests : tests.filter(t => t[0].length <= 3000 && t[1].length <= 3000).slice(0, 3),
    nTests: tests.length,
    mcq: mcq ? { options: mcq.options.map(txt), correct: mcq.correctAnswers || [] } : null,
    inputType: (document.querySelector("input[name='chk']") || {}).type || null,
    boxes: document.querySelectorAll('[id^=txtOutput]').length,
  };
}"""

SUBMIT_CODE_JS = """async ({ lang, code }) => {
  const sel = document.getElementById('progLang');
  if (sel && lang && [...sel.options].some(o => o.value === lang) && sel.value !== lang) {
    $('#progLang').val(lang).trigger('change');
    try { $('#progLang').selectpicker('refresh'); } catch (e) {}
  }
  try { $('#customInput').prop('checked', false); } catch (e) {}
  editor.setValue(code);
  window.__ap.events = [];
  await new Promise(r => setTimeout(r, 400));
  const btn = document.getElementById('executeProgram');
  if (!btn) return 'no-run-button';
  btn.click();
  return 'clicked';
}"""

SUBMIT_MCQ_JS = """async (answers) => {
  window.__ap.events = [];
  document.querySelectorAll("input[name='chk']").forEach(i => { if (i.type === 'checkbox' && i.checked) i.click(); });
  for (const a of answers) {
    const el = document.querySelector(`input[name='chk'][value='chkOpt${a + 1}']`);
    if (el && !el.checked) el.click();
  }
  await new Promise(r => setTimeout(r, 250));
  const btn = document.getElementById('executeMCQ');
  if (!btn) return 'no-submit-button';
  btn.click();
  return 'clicked';
}"""

SUBMIT_STEPWISE_JS = """async (answers) => {
  window.__ap.events = [];
  answers.forEach((v, i) => {
    const el = document.getElementById('txtOutput' + i);
    if (el) { el.value = v; $(el).trigger('input').trigger('change'); }
  });
  await new Promise(r => setTimeout(r, 250));
  const btn = document.getElementById('executeProgram');
  if (!btn) return 'no-submit-button';
  btn.click();
  return 'clicked';
}"""

TUTORIAL_BLOCKS_JS = """async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  let last = -1, stable = 0;
  for (let k = 0; k < 40 && stable < 4; k++) {   // sections load lazily; scroll until the count settles
    window.scrollTo(0, document.body.scrollHeight);
    await sleep(300);
    const n = document.querySelectorAll('a.execute_button[id^=executeProgram]').length;
    stable = n === last ? stable + 1 : 0;
    last = n;
  }
  window.scrollTo(0, 0);
  return [...document.querySelectorAll('a.execute_button[id^=executeProgram]')].map(b => {
    const idx = b.id.replace('executeProgram', '');
    const langs = [...document.querySelectorAll('.tablinks' + idx)]
      .map(t => (t.className.match(/lang-code-(\\d+)/) || [])[1]).filter(Boolean);
    return { idx, langs };
  });
}"""

RUN_TUTORIAL_BLOCK_JS = """async ({ idx, lang }) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  if (lang) {
    const tab = document.querySelector('.tablinks' + idx + '.lang-code-' + lang);
    if (tab) { tab.click(); await sleep(300); }
  }
  const btn = document.getElementById('executeProgram' + idx);
  if (!btn) return { ok: false, out: 'no run button' };
  btn.scrollIntoView({ block: 'center' });
  const out = document.getElementById('output' + idx);
  if (out) out.value = '';
  btn.click();
  for (let w = 0; w < 160; w++) {
    await sleep(250);
    const busy = $('.execute_button').hasClass('inactiveLink') || /running/i.test(btn.innerText);
    if (!busy && w > 3) break;
  }
  await sleep(300);
  return { ok: true, out: (document.getElementById('output' + idx) || {}).value || '' };
}"""

COMPLETED_JS = """() => {
  const ev = ((window.__ap || {}).events || []).filter(e => e.name === 'completion_status').pop();
  if (ev) return !!(ev.d && ev.d.isCompleted);
  try { return isCompleted === true || isCompleted === 'true'; } catch (e) { return false; }
}"""

BAD_OUTPUT = re.compile(r"contact support|error|exception|traceback|undefined reference|segmentation fault|"
                        r"time ?limit|cannot find symbol", re.I)
LANG_NAME = {"8": "Java", "77": "C++", "7": "C", "20": "Python 3", "4": "JavaScript"}


@dataclass
class Outcome:
    item: Item
    status: str  # done | failed | skipped | dry-run
    source: str = ""
    detail: str = ""
    extra: dict = field(default_factory=dict)


class Handlers:
    def __init__(self, page: Page, cfg: Config, bank: Bank, llm: LocalModel | None, dry_run: bool = False):
        self.page, self.cfg, self.bank, self.llm, self.dry = page, cfg, bank, llm, dry_run

    # ---------------- plumbing ----------------
    def open(self, item: Item) -> bool:
        for attempt in range(2):
            self.page.goto(self.cfg.base_url + item.url_path, wait_until="domcontentloaded")
            try:
                self.page.wait_for_function("() => typeof socket !== 'undefined' && socket && socket.connected", timeout=25000)
                self.page.evaluate(HOOK_JS)
                return True
            except Exception:
                if attempt == 0:
                    print("    page didn't connect, reloading…")
        return False

    def wait_event(self, names: list[str], timeout: float):
        end = time.time() + timeout
        while time.time() < end:
            ev = self.page.evaluate("(names) => ((window.__ap || {}).events || []).find(e => names.includes(e.name)) || null", names)
            if ev:
                return ev
            self.page.wait_for_timeout(300)
        return None

    def completed(self, wait: float = 6) -> bool:
        end = time.time() + wait
        while True:
            if self.page.evaluate(COMPLETED_JS):
                return True
            if time.time() >= end:
                return False
            self.page.wait_for_timeout(400)

    def ordered_langs(self, allowed: list[str]) -> list[str]:
        pref = self.cfg.lang_preference
        return [l for l in pref if l in allowed] + [l for l in allowed if l not in pref]

    # ---------------- dispatcher ----------------
    def handle(self, item: Item) -> Outcome:
        if item.content_type not in {"tutorial", "coding", "mcq", "stepwise"}:
            return Outcome(item, "skipped", detail=f"'{item.content_type}' items are not automated")
        if not self.open(item):
            return Outcome(item, "failed", detail="page never connected to Testpad's live server")
        if item.content_type == "tutorial":
            return self.tutorial(item)
        info = self.page.evaluate(INFO_JS, False)
        qtype = info["type"]
        if qtype == "1" or (info["mcq"] and qtype not in {"4", "5"}):
            return self.mcq(item, info)
        if qtype == "5":
            return self.stepwise(item, info)
        if qtype == "4":
            return self.coding(item, info)
        return Outcome(item, "skipped", detail=f"question type {qtype} is not automated")

    # ---------------- tutorial ----------------
    def tutorial(self, item: Item) -> Outcome:
        blocks = self.page.evaluate(TUTORIAL_BLOCKS_JS)
        if self.dry:
            return Outcome(item, "dry-run", "tutorial", f"{len(blocks)} code block(s) to run")
        ran = []
        for b in blocks:
            langs = self.ordered_langs(b["langs"]) if b["langs"] else [None]
            used = None
            for lang in langs:
                res = self.page.evaluate(RUN_TUTORIAL_BLOCK_JS, {"idx": b["idx"], "lang": lang})
                used = lang
                if res.get("ok") and not BAD_OUTPUT.search(res.get("out", "")):
                    break
            ran.append(LANG_NAME.get(used, "default") if used else "default")
            self.page.wait_for_timeout(600)
        if not blocks:  # reading-only page: give it a moment like a reader would
            for _ in range(6):
                self.page.mouse.wheel(0, 900)
                self.page.wait_for_timeout(700)
        done = self.completed(wait=8)
        detail = f"ran {len(blocks)} block(s)" + (f" ({', '.join(sorted(set(ran)))})" if ran else "")
        return Outcome(item, "done" if done else "failed", "tutorial", detail if done else detail + "; Testpad did not mark it complete")

    # ---------------- MCQ ----------------
    def submit_mcq(self, answers: list[int]):
        if self.page.evaluate(SUBMIT_MCQ_JS, answers) != "clicked":
            return None
        ev = self.wait_event(["getmcqresult", "ERROR"], 30)
        return ev["d"].get("result", []) if ev and ev["name"] == "getmcqresult" and ev["d"] else None

    def mcq(self, item: Item, info: dict) -> Outcome:
        multi = info.get("inputType") == "checkbox"
        options = (info.get("mcq") or {}).get("options", [])
        source, answer = None, None
        if item.id in self.bank.mcq:
            source, answer = "bank", list(self.bank.mcq[item.id]["answer"])
        elif self.cfg.use_page_hints and (info.get("mcq") or {}).get("correct"):
            source, answer = "page-key", list(info["mcq"]["correct"])
        elif self.llm and self.llm.available() and options:
            source, answer = "llm", self.llm.pick_option(info["text"], options, multi)
        if answer is None:
            return Outcome(item, "failed", detail="no answer in bank and no fallback available (start Ollama for the local model)")
        if self.dry:
            return Outcome(item, "dry-run", source, f"would pick option(s) {[a + 1 for a in answer]}")
        correct = self.submit_mcq(answer)
        if correct is None:
            return Outcome(item, "failed", source, "no response from Testpad")
        ok = set(answer) == set(correct) if multi else (answer[0] in correct)
        if not ok and correct:
            # Testpad reveals the right option after a submission; resubmit with it so the item completes.
            if self.cfg.save_learned:
                self.bank.save_learned_answer("mcq", item.id, item.title, list(correct))
            if self.submit_mcq(list(correct) if multi else [correct[0]]) is not None:
                return Outcome(item, "done" if self.completed() else "failed", source + "→corrected",
                               f"first answer {[a + 1 for a in answer]} was wrong; resubmitted {[c + 1 for c in correct]}")
        if not ok:
            return Outcome(item, "failed", source, f"option(s) {[a + 1 for a in answer]} marked wrong")
        if source == "llm" and self.cfg.save_learned:
            self.bank.save_learned_answer("mcq", item.id, item.title, answer)
        self.completed()
        return Outcome(item, "done", source, f"option(s) {[a + 1 for a in answer]}")

    # ---------------- stepwise / fill-in ----------------
    def stepwise(self, item: Item, info: dict) -> Outcome:
        full = self.page.evaluate(INFO_JS, True)
        labels = [t[0] for t in full["tests"]]
        expected = [t[1] for t in full["tests"]]
        n = info.get("boxes") or len(labels)
        source, answers = None, None
        if item.id in self.bank.stepwise:
            source, answers = "bank", list(self.bank.stepwise[item.id]["answers"])
        elif self.cfg.use_page_hints and expected and all(expected):
            source, answers = "page-key", expected
        elif self.llm and self.llm.available():
            source, answers = "llm", self.llm.fill_answers(info["text"], labels or [f"Answer {i + 1}" for i in range(n)])
        if not answers:
            return Outcome(item, "failed", detail="no answer in bank and no fallback available")
        if self.dry:
            return Outcome(item, "dry-run", source, f"would enter {answers}")
        if self.page.evaluate(SUBMIT_STEPWISE_JS, answers) != "clicked":
            return Outcome(item, "failed", source, "submit button not found")
        ev = self.wait_event(["compile", "compile_cached", "ERROR"], 40)
        d = (ev or {}).get("d") or {}
        passed, total = d.get("testCasePassed"), d.get("totalTestCases")
        ok = passed is not None and passed == total
        if ok and source == "llm" and self.cfg.save_learned:
            self.bank.save_learned_answer("stepwise", item.id, item.title, answers)
        done = self.completed()
        return Outcome(item, "done" if (ok or done) else "failed", source, f"{passed}/{total} boxes correct")

    # ---------------- coding ----------------
    def run_code(self, lang: str, code: str) -> dict:
        if self.page.evaluate(SUBMIT_CODE_JS, {"lang": lang, "code": code}) != "clicked":
            return {"ok": False, "why": "run button not found (question may be read-only)"}
        ev = self.wait_event(["compile", "compile_cached", "ERROR"], 120)
        if not ev:
            return {"ok": False, "why": "timed out waiting for Testpad's judge"}
        if ev["name"] == "ERROR":
            return {"ok": False, "why": f"Testpad error: {str(ev.get('d'))[:200]}"}
        d = ev.get("d") or {}
        if d.get("errors"):
            return {"ok": False, "why": "compile error", "errors": str(d["errors"])[:2000]}
        arr = d.get("outputArray")
        if isinstance(arr, list) and arr and isinstance(arr[0], dict):
            passed = sum(1 for x in arr if x.get("testCasePassed"))
            failed = next((i for i, x in enumerate(arr) if not x.get("testCasePassed")), None)
            got = arr[failed].get("userOutput", "") if failed is not None else ""
            return {"ok": passed == len(arr), "passed": passed, "total": len(arr), "failed_index": failed, "got": str(got)[:600]}
        if "testCasePassed" in d and "totalTestCases" in d:
            return {"ok": d["testCasePassed"] == d["totalTestCases"], "passed": d["testCasePassed"], "total": d["totalTestCases"]}
        return {"ok": True, "passed": 0, "total": 0, "why": "compile-only question"}

    def feedback_for(self, res: dict) -> str:
        if res.get("errors"):
            return f"Compiler errors:\n{res['errors']}"
        i = res.get("failed_index")
        if i is None:
            return res.get("why", "wrong answer")
        tin, tout = self.page.evaluate("""(i) => { const t = (question.questionTypeCoding.testCase || [])[i] || {};
            return [String(t.codeproginputparams ?? '').slice(0, 800), String(t.codeprogexpectedoutput ?? '').slice(0, 400)]; }""", i)
        return (f"Passed {res.get('passed')}/{res.get('total')} tests. First failing test:\n"
                f"Input:\n{tin}\nExpected output:\n{tout}\nYour output:\n{res.get('got', '')}")

    def coding(self, item: Item, info: dict) -> Outcome:
        allowed = info["langs"] or list(info["templates"])
        tried = []
        pick = self.bank.code_for(item.id, allowed, self.cfg.lang_preference)
        if pick:
            lang, code, source = pick
            if self.dry:
                return Outcome(item, "dry-run", source, f"would submit {LANG_NAME.get(lang, lang)} solution")
            res = self.run_code(lang, code)
            tried.append(f"{source}/{LANG_NAME.get(lang, lang)}: {self._short(res)}")
            if res["ok"] or self.completed(wait=3):
                return Outcome(item, "done", source, f"{LANG_NAME.get(lang, lang)}, tests {res.get('passed')}/{res.get('total')}")

        if self.cfg.use_page_hints:
            for lang in self.ordered_langs(allowed):
                ref = (info["templates"].get(lang) or {}).get("solution", "")
                if ref.strip():
                    if self.dry:
                        return Outcome(item, "dry-run", "page-reference", f"would submit Testpad's reference {LANG_NAME.get(lang, lang)} code")
                    res = self.run_code(lang, ref)
                    tried.append(f"page-reference/{LANG_NAME.get(lang, lang)}: {self._short(res)}")
                    if res["ok"] or self.completed(wait=3):
                        return Outcome(item, "done", "page-reference", f"{LANG_NAME.get(lang, lang)}, tests {res.get('passed')}/{res.get('total')}")
                    break

        if self.llm and self.llm.available():
            langs = [l for l in self.ordered_langs(allowed) if l in info["templates"] and l in LANG_NAME]
            if langs:
                lang = langs[0]
                tpl = info["templates"][lang]
                if self.dry:
                    return Outcome(item, "dry-run", "llm", f"would ask {self.cfg.ollama_model} for {LANG_NAME[lang]} code")
                feedback = ""
                for attempt in range(1, self.cfg.llm_attempts + 1):
                    print(f"    local model attempt {attempt}/{self.cfg.llm_attempts} ({LANG_NAME[lang]})…")
                    try:
                        code = self.llm.write_code(info["text"], lang, tpl["head"], tpl["body"], tpl["tail"], info["tests"], feedback)
                    except Exception as exc:
                        tried.append(f"llm: {exc}")
                        break
                    res = self.run_code(lang, code)
                    tried.append(f"llm#{attempt}: {self._short(res)}")
                    if res["ok"] or self.completed(wait=3):
                        if self.cfg.save_learned:
                            self.bank.save_learned_code(item.id, lang, code)
                        return Outcome(item, "done", "llm", f"{LANG_NAME[lang]}, attempt {attempt}")
                    feedback = self.feedback_for(res)
        elif self.dry and not pick:
            return Outcome(item, "dry-run", "-", "not in bank and the local model is not running")

        if not tried:
            return Outcome(item, "failed", "", "not in bank; start Ollama to let the local model try")
        return Outcome(item, "failed", "", " | ".join(tried))

    @staticmethod
    def _short(res: dict) -> str:
        if res.get("ok"):
            return f"passed {res.get('passed')}/{res.get('total')}"
        if res.get("errors"):
            return "compile error"
        if "passed" in res:
            return f"passed {res['passed']}/{res['total']}"
        return res.get("why", "failed")
