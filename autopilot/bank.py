"""The solution bank: hand-written answers first, then anything the local model has solved before."""
from __future__ import annotations

import json
from pathlib import Path

from .localjudge import LANG_EXT


class Bank:
    def __init__(self, bank_dir: Path):
        self.dir = bank_dir
        self.coding_dir = bank_dir / "coding"
        self.learned_dir = bank_dir / "learned"
        data = json.loads((bank_dir / "answers.json").read_text())
        self.mcq: dict = data.get("mcq", {})
        self.stepwise: dict = data.get("stepwise", {})
        learned_answers = self.learned_dir / "answers.json"
        if learned_answers.exists():
            extra = json.loads(learned_answers.read_text())
            for k, v in extra.get("mcq", {}).items():
                self.mcq.setdefault(k, v)
            for k, v in extra.get("stepwise", {}).items():
                self.stepwise.setdefault(k, v)

    def code_for(self, qid: str, allowed_langs: list[str], preference: list[str]) -> tuple[str, str, str] | None:
        """Return (lang, code, source) for the best available language, or None."""
        order = [l for l in preference if l in allowed_langs] + [l for l in allowed_langs if l not in preference]
        for folder, source in ((self.coding_dir, "bank"), (self.learned_dir, "learned")):
            for lang in order:
                ext = LANG_EXT.get(lang)
                if ext and (folder / f"{qid}{ext}").exists():
                    return lang, (folder / f"{qid}{ext}").read_text(), source
        return None

    def has_code(self, qid: str) -> bool:
        return any((d / f"{qid}{ext}").exists() for d in (self.coding_dir, self.learned_dir) for ext in LANG_EXT.values())

    def save_learned_code(self, qid: str, lang: str, code: str) -> None:
        self.learned_dir.mkdir(parents=True, exist_ok=True)
        (self.learned_dir / f"{qid}{LANG_EXT[lang]}").write_text(code)

    def save_learned_answer(self, kind: str, qid: str, title: str, value) -> None:
        self.learned_dir.mkdir(parents=True, exist_ok=True)
        path = self.learned_dir / "answers.json"
        data = json.loads(path.read_text()) if path.exists() else {"mcq": {}, "stepwise": {}}
        key = "answer" if kind == "mcq" else "answers"
        data.setdefault(kind, {})[qid] = {"title": title, key: value}
        path.write_text(json.dumps(data, indent=2))
        (self.mcq if kind == "mcq" else self.stepwise)[qid] = data[kind][qid]
