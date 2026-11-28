"""Browser session, login and course discovery for Testpad (CodeQuotient platform)."""
from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass

from playwright.sync_api import BrowserContext, Page, Playwright, TimeoutError as PwTimeout

from .config import Config

COURSE_LINK_RE = re.compile(r"/(?:attempt/attempt(?:tutorial|question)|user-dashboard)/([0-9a-f]{24})")
CONTENT_TYPES = {"1": "mcq", "2": "subjective", "3": "coding", "4": "stepwise", "5": "tutorial",
                 "6": "quiz", "9": "web", "10": "project"}


@dataclass
class Item:
    course_id: str
    section_index: int
    section_title: str
    id: str
    content_type: str  # mcq | coding | stepwise | tutorial | ...
    title: str
    completed: bool

    @property
    def url_path(self) -> str:
        kind = "attempttutorial" if self.content_type == "tutorial" else "attemptquestion"
        return f"/attempt/{kind}/{self.course_id}/{self.id}"


def launch(pw: Playwright, cfg: Config) -> tuple[BrowserContext, Page]:
    cfg.profile_dir.mkdir(parents=True, exist_ok=True)
    kwargs = dict(headless=cfg.headless, viewport={"width": 1366, "height": 850}, args=["--disable-blink-features=AutomationControlled"])
    if cfg.browser_path:
        kwargs["executable_path"] = cfg.browser_path
    elif cfg.browser_channel:
        kwargs["channel"] = cfg.browser_channel
    try:
        ctx = pw.chromium.launch_persistent_context(str(cfg.profile_dir), **kwargs)
    except Exception as exc:  # most often: browser binary not installed
        sys.exit(f"Could not start the browser ({exc}).\nRun `python -m playwright install chromium`, "
                 f"or set BROWSER_CHANNEL=chrome in .env to use your installed Google Chrome.")
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.set_default_timeout(30000)
    return ctx, page


def is_logged_in(page: Page) -> bool:
    try:
        return page.locator("a[href='/logout']").count() > 0
    except Exception:
        return False


def login(page: Page, cfg: Config) -> None:
    page.goto(f"{cfg.base_url}/user-dashboard", wait_until="domcontentloaded")
    page.wait_for_timeout(1500)
    if is_logged_in(page):
        print("✓ Already signed in (saved browser session)")
        return

    print("→ Signing in…")
    page.goto(f"{cfg.base_url}/", wait_until="domcontentloaded")
    filled = False
    deadline = time.time() + 25
    while time.time() < deadline and not filled:
        for frame in page.frames:  # the login form lives in an iframe on login.testpad…
            try:
                pwd = frame.locator("input[type='password']:visible").first
                if pwd.count() == 0:
                    continue
                user = frame.locator(
                    "input:visible:not([type='password']):not([type='hidden']):not([type='checkbox'])"
                    ":not([type='radio']):not([type='submit']):not([type='button'])").first
                user.fill(cfg.username)
                pwd.fill(cfg.password)
                submit = frame.locator("button[type='submit']:visible, input[type='submit']:visible").first
                if submit.count():
                    submit.click()
                else:
                    pwd.press("Enter")
                filled = True
                break
            except Exception:
                continue
        if not filled:
            page.wait_for_timeout(1000)

    try:
        page.wait_for_url(re.compile(r".*/user-dashboard.*"), timeout=20000)
    except PwTimeout:
        pass
    page.wait_for_timeout(1500)
    if is_logged_in(page):
        print("✓ Signed in")
        return

    if cfg.headless:
        sys.exit("Sign-in did not finish (a CAPTCHA or OTP may be needed). Run once with HEADLESS=false, "
                 "finish signing in in the browser window, then headless runs will reuse that session.")
    print("! Couldn't finish signing in automatically (CAPTCHA, OTP or a changed login page).")
    print("  Please complete the sign-in in the browser window. Waiting up to 5 minutes…")
    end = time.time() + 300
    while time.time() < end:
        page.wait_for_timeout(2000)
        if "user-dashboard" in page.url or is_logged_in(page):
            if not is_logged_in(page):
                page.goto(f"{cfg.base_url}/user-dashboard", wait_until="domcontentloaded")
            print("✓ Signed in")
            return
    sys.exit("Timed out waiting for sign-in.")


def find_courses(page: Page, cfg: Config) -> list[tuple[str, str]]:
    """Return [(course_id, title)] for dashboard modules matching any name in cfg.courses."""
    page.goto(f"{cfg.base_url}/user-dashboard", wait_until="domcontentloaded")
    page.wait_for_timeout(1500)
    # Completed courses render the title without an href, so name icon links from their own card's title.
    links = page.evaluate("""() => [...document.querySelectorAll('a')].map(a => {
        let text = (a.innerText || '').trim();
        for (let p = a.parentElement; !text && p; p = p.parentElement) {
            const titles = p.querySelectorAll('.course-title');
            if (titles.length === 1) text = (titles[0].innerText || '').trim();
            if (titles.length) break;
        }
        return [a.getAttribute('href') || '', text];
    })""")
    found: dict[str, str] = {}
    for href, text in links:
        m = COURSE_LINK_RE.search(href)
        if m and text and m.group(1) not in found:
            found[m.group(1)] = text
    wanted = []
    for name in cfg.courses:
        if re.fullmatch(r"[0-9a-f]{24}", name):
            wanted.append((name, found.get(name, name)))
            continue
        matches = [(cid, t) for cid, t in found.items() if name.lower() in t.lower()]
        if not matches:
            print(f"! No module on your dashboard matches '{name}'. Available modules:")
            for t in found.values():
                print(f"    - {t}")
        wanted += [m for m in matches if m not in wanted]
    return wanted


def list_items(page: Page, course_id: str) -> list[Item]:
    """All sections and items of a course with completion status, via Testpad's own JSON API."""
    data = page.evaluate("""async (cid) => {
        const out = [];
        for (let i = 0; i < 80; i++) {
            let seg, prog;
            try {
                seg = await fetch(`/api/user-dashboard/segmentTitle/${cid}/${i}`).then(r => r.ok ? r.json() : null);
            } catch (e) { seg = null; }
            if (!seg || !seg.titles || !seg.titles.length) break;
            try {
                prog = await fetch(`/api/user-dashboard/${cid}/${i}`).then(r => r.ok ? r.json() : null);
            } catch (e) { prog = null; }
            const done = {};
            ((prog && prog.result) || []).forEach(x => { done[String(x._id)] = !!(x.userAnswer && x.userAnswer.completed); });
            out.push({ index: i, title: (seg.segmentData && seg.segmentData.title) || `Section ${i + 1}`,
                       items: seg.titles.map(t => ({ id: String(t._id), type: String(t.type), title: t.title, done: !!done[String(t._id)] })) });
        }
        return out;
    }""", course_id)
    items: list[Item] = []
    for sec in data:
        for it in sec["items"]:
            items.append(Item(course_id, sec["index"], sec["title"], it["id"],
                              CONTENT_TYPES.get(it["type"], f"type{it['type']}"), it["title"], it["done"]))
    return items


def section_selected(item: Item, cfg: Config) -> bool:
    if not cfg.sections:
        return True
    for s in cfg.sections:
        if s.isdigit() and int(s) == item.section_index + 1:
            return True
        if not s.isdigit() and s.lower() in item.section_title.lower():
            return True
    return False
