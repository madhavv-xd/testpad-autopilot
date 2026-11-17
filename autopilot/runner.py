"""Top-level commands: run, list, verify."""
from __future__ import annotations

import json
import random
import time
from collections import Counter
from datetime import datetime

from playwright.sync_api import sync_playwright

from .bank import Bank
from .config import Config
from .handlers import INFO_JS, LANG_NAME, Handlers, Outcome
from .llm import LocalModel
from .localjudge import judge
from .testpad import Item, find_courses, launch, list_items, login, section_selected


def _progress(items: list[Item]) -> str:
    done = sum(i.completed for i in items)
    return f"{done}/{len(items)} done"


def _print_sections(items: list[Item], bank: Bank) -> None:
    by_sec: dict[int, list[Item]] = {}
    for it in items:
        by_sec.setdefault(it.section_index, []).append(it)
    for idx, its in by_sec.items():
        kinds = Counter(i.content_type for i in its)
        in_bank = sum(1 for i in its if bank.has_code(i.id) or i.id in bank.mcq or i.id in bank.stepwise)
        answerable = sum(1 for i in its if i.content_type in {"coding", "mcq", "stepwise"})
        print(f"  {idx + 1:>2}. {its[0].section_title:<30} {_progress(its):>12}   "
              f"{', '.join(f'{v} {k}' for k, v in kinds.items())}   bank: {in_bank}/{answerable}")


def cmd_list(cfg: Config) -> None:
    bank = Bank(cfg.bank_dir)
    with sync_playwright() as pw:
        ctx, page = launch(pw, cfg)
        try:
            login(page, cfg)
            for cid, title in find_courses(page, cfg):
                items = list_items(page, cid)
                print(f"\n{title}  ({_progress(items)})")
                _print_sections(items, bank)
        finally:
            ctx.close()


def cmd_run(cfg: Config, dry_run: bool = False, limit: int | None = None) -> None:
    bank = Bank(cfg.bank_dir)
    llm = LocalModel(cfg.ollama_url, cfg.ollama_model) if cfg.use_llm else None
    if llm:
        print(f"Local model: {'ready (' + cfg.ollama_model + ')' if llm.available() else 'not running (bank and page fallbacks only)'}")
    outcomes: list[Outcome] = []
    started = datetime.now()
    with sync_playwright() as pw:
        ctx, page = launch(pw, cfg)
        handlers = Handlers(page, cfg, bank, llm, dry_run=dry_run)
        try:
            login(page, cfg)
            courses = find_courses(page, cfg)
            if not courses:
                print("Nothing to do: no matching course. Set COURSES in .env.")
                return
            for cid, title in courses:
                items = list_items(page, cid)
                print(f"\n=== {title}  ({_progress(items)}) ===")
                todo = [i for i in items if section_selected(i, cfg) and not (cfg.skip_completed and i.completed)]
                if limit is not None:
                    todo = todo[:limit]
                print(f"{len(todo)} item(s) to work on{' (dry run: nothing will be submitted)' if dry_run else ''}\n")
                for n, item in enumerate(todo, 1):
                    print(f"[{n}/{len(todo)}] §{item.section_index + 1} {item.section_title} › {item.title}  ({item.content_type})")
                    try:
                        out = handlers.handle(item)
                    except Exception as exc:  # keep going; one bad page shouldn't stop the run
                        out = Outcome(item, "failed", detail=f"{type(exc).__name__}: {str(exc)[:300]}")
                    mark = {"done": "✓", "failed": "✗", "skipped": "–", "dry-run": "·"}.get(out.status, "?")
                    print(f"    {mark} {out.status}{' via ' + out.source if out.source else ''}  {out.detail}")
                    outcomes.append(out)
                    if not dry_run and n < len(todo):
                        time.sleep(random.uniform(cfg.min_delay, cfg.max_delay))
                if not dry_run:
                    after = list_items(page, cid)
                    print(f"\nProgress on Testpad now: {_progress(after)}")
                    _print_sections(after, bank)
        finally:
            ctx.close()
            _save_log(cfg, outcomes, started, dry_run)
    counts = Counter(o.status for o in outcomes)
    print("\nSummary: " + ", ".join(f"{v} {k}" for k, v in counts.items()) if outcomes else "\nNothing to do — everything is already complete.")
    failed = [o for o in outcomes if o.status == "failed"]
    if failed:
        print("Needs a look:")
        for o in failed:
            print(f"  - {o.item.title}: {o.detail}")


def cmd_verify(cfg: Config) -> None:
    """Compile every bank solution on this machine against the question's full test set. Submits nothing."""
    bank = Bank(cfg.bank_dir)
    results = Counter()
    with sync_playwright() as pw:
        ctx, page = launch(pw, cfg)
        try:
            login(page, cfg)
            for cid, title in find_courses(page, cfg):
                print(f"\n=== {title} ===")
                for item in list_items(page, cid):
                    if item.content_type != "coding" or not section_selected(item, cfg):
                        continue
                    page.goto(cfg.base_url + item.url_path, wait_until="domcontentloaded")
                    page.wait_for_function("() => typeof question !== 'undefined'", timeout=30000)
                    info = page.evaluate(INFO_JS, True)
                    pick = bank.code_for(item.id, list(info["templates"]), cfg.lang_preference)
                    if not pick:
                        print(f"  –  {item.title}: not in bank")
                        results["missing"] += 1
                        continue
                    lang, code, _ = pick
                    tpl = info["templates"][lang]
                    res = judge(lang, tpl["head"], code, tpl["tail"], [tuple(t) for t in info["tests"]], timeout=20)
                    mark = "✓" if res.status == "OK" else "✗"
                    print(f"  {mark}  {item.title} [{LANG_NAME.get(lang, lang)}] {res.status} {res.passed}/{res.total}")
                    if res.status not in {"OK"}:
                        print("     " + res.detail.replace("\n", "\n     ")[:1200])
                    results[res.status] += 1
        finally:
            ctx.close()
    print("\nVerify summary: " + ", ".join(f"{v} {k}" for k, v in results.items()))


def _save_log(cfg: Config, outcomes: list[Outcome], started: datetime, dry_run: bool) -> None:
    if not outcomes:
        return
    cfg.runs_dir.mkdir(exist_ok=True)
    path = cfg.runs_dir / f"{'dryrun' if dry_run else 'run'}-{started:%Y%m%d-%H%M%S}.json"
    path.write_text(json.dumps([{
        "section": o.item.section_title, "title": o.item.title, "id": o.item.id, "type": o.item.content_type,
        "status": o.status, "source": o.source, "detail": o.detail} for o in outcomes], indent=2))
    print(f"\nLog saved to {path.relative_to(cfg.runs_dir.parent)}")
