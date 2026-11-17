#!/usr/bin/env python3
"""Testpad Autopilot — works through a Testpad (Chitkara) practice module for you.

  python run.py            do everything that isn't complete yet
  python run.py --dry-run  show what it would do, submit nothing
  python run.py list       show sections and progress
  python run.py verify     compile the bank on this machine against the full tests (submits nothing)

Options: --course "Algorithm Design"  --sections 2,3  --limit 5  --headless
"""
import argparse
import sys

from autopilot.config import Config
from autopilot.runner import cmd_list, cmd_run, cmd_verify


def main() -> None:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles can't always print ✓ / §
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Testpad Autopilot")
    ap.add_argument("command", nargs="?", default="run", choices=["run", "list", "verify"])
    ap.add_argument("--dry-run", action="store_true", help="plan only; don't submit anything")
    ap.add_argument("--course", action="append", help="course name (or id) to work on; repeatable")
    ap.add_argument("--sections", help="comma-separated section numbers or names, e.g. 2,3 or Heap,Graphs")
    ap.add_argument("--limit", type=int, help="stop after this many items")
    ap.add_argument("--headless", action="store_true", help="hide the browser window")
    ap.add_argument("--redo", action="store_true", help="also redo items Testpad already shows as complete")
    args = ap.parse_args()

    cfg = Config()
    if args.course:
        cfg.courses = args.course
    if args.sections:
        cfg.sections = [s.strip() for s in args.sections.split(",") if s.strip()]
    if args.headless:
        cfg.headless = True
    if args.redo:
        cfg.skip_completed = False
    cfg.validate()

    if args.command == "list":
        cmd_list(cfg)
    elif args.command == "verify":
        cmd_verify(cfg)
    else:
        cmd_run(cfg, dry_run=args.dry_run, limit=args.limit)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("\nStopped.")
