"""Settings, read from .env (see .env.example)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def _bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def _list(name: str) -> list[str]:
    raw = os.getenv(name, "")
    return [p.strip() for p in raw.split(",") if p.strip()]


@dataclass
class Config:
    username: str = field(default_factory=lambda: os.getenv("TESTPAD_USERNAME", "").strip())
    password: str = field(default_factory=lambda: os.getenv("TESTPAD_PASSWORD", ""))
    base_url: str = field(default_factory=lambda: os.getenv("TESTPAD_URL", "https://course.testpad.chitkara.edu.in").rstrip("/"))

    # Which course(s): names are matched case-insensitively against the dashboard titles.
    courses: list[str] = field(default_factory=lambda: _list("COURSES") or ["Algorithm Design"])
    # Optional: only these sections (1-based numbers or title words), e.g. "2,3" or "Heap,Graphs"
    sections: list[str] = field(default_factory=lambda: _list("SECTIONS"))

    # Language preference for coding questions (8 = Java, 77 = C++, 7 = C)
    lang_preference: list[str] = field(default_factory=lambda: _list("LANG_PREFERENCE") or ["8", "77", "7"])

    headless: bool = field(default_factory=lambda: _bool("HEADLESS", False))
    browser_channel: str = field(default_factory=lambda: os.getenv("BROWSER_CHANNEL", "").strip())  # "", "chrome", "msedge"
    browser_path: str = field(default_factory=lambda: os.getenv("BROWSER_PATH", "").strip())
    profile_dir: Path = field(default_factory=lambda: ROOT / os.getenv("PROFILE_DIR", ".browser-profile"))

    min_delay: float = field(default_factory=lambda: float(os.getenv("MIN_DELAY", "1.5")))
    max_delay: float = field(default_factory=lambda: float(os.getenv("MAX_DELAY", "4")))
    skip_completed: bool = field(default_factory=lambda: _bool("SKIP_COMPLETED", True))

    # Fallbacks when a question is not in the bank
    use_page_hints: bool = field(default_factory=lambda: _bool("USE_PAGE_HINTS", True))
    use_llm: bool = field(default_factory=lambda: _bool("USE_LLM", True))
    ollama_url: str = field(default_factory=lambda: os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/"))
    ollama_model: str = field(default_factory=lambda: os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b"))
    llm_attempts: int = field(default_factory=lambda: int(os.getenv("LLM_ATTEMPTS", "3")))
    save_learned: bool = field(default_factory=lambda: _bool("SAVE_LEARNED", True))

    bank_dir: Path = ROOT / "bank"
    runs_dir: Path = ROOT / "runs"

    def validate(self) -> None:
        if not self.username or not self.password:
            raise SystemExit("Set TESTPAD_USERNAME and TESTPAD_PASSWORD in .env (copy .env.example to .env first).")
