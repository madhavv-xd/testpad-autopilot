"""Local-model fallback through Ollama (https://ollama.com). Runs on your own machine: no API key, no cloud.

Only used for questions that are not in the bank. Every answer it produces is still checked by
Testpad's own judge, and failures are fed back to the model for another try.
"""
from __future__ import annotations

import re

import requests

LANG_NAME = {"8": "Java", "77": "C++", "7": "C"}

SYSTEM = (
    "You are an expert competitive programmer. You write correct, efficient, compilable code "
    "and follow the requested output format exactly."
)


class LocalModel:
    def __init__(self, url: str, model: str):
        self.url = url
        self.model = model
        self._available: bool | None = None

    def available(self) -> bool:
        if self._available is None:
            try:
                r = requests.get(f"{self.url}/api/tags", timeout=3)
                names = [m.get("name", "") for m in r.json().get("models", [])]
                self._available = r.ok and any(n == self.model or n.split(":")[0] == self.model.split(":")[0] for n in names)
                if r.ok and not self._available:
                    print(f"  [llm] Ollama is running but model '{self.model}' is not pulled. Run: ollama pull {self.model}")
            except requests.RequestException:
                self._available = False
        return self._available

    def chat(self, prompt: str, temperature: float = 0.2) -> str:
        r = requests.post(
            f"{self.url}/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "options": {"temperature": temperature, "num_ctx": 8192},
                "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            },
            timeout=600,
        )
        r.raise_for_status()
        return r.json()["message"]["content"]

    # ---------- coding ----------
    def write_code(self, statement: str, lang: str, head: str, body: str, tail: str,
                   samples: list[tuple[str, str]], feedback: str = "") -> str:
        lang_name = LANG_NAME.get(lang, "Java")
        sample_txt = "\n".join(f"Input:\n{i}\nExpected output:\n{o}\n" for i, o in samples[:3])
        prompt = f"""Solve this programming problem in {lang_name}.

PROBLEM:
{statement}

The final program is assembled as HEAD + YOUR CODE + TAIL. You must NOT repeat HEAD or TAIL.

HEAD (fixed, already present above your code):
```
{head}
```

TEMPLATE for your code (replace it completely; keep the same class/function names and signatures):
```
{body}
```

TAIL (fixed, already present below your code; it reads input and prints results):
```
{tail}
```

Examples:
{sample_txt}
Rules:
- Return ONLY the code that replaces the template, inside one ```{lang_name.lower()} code block.
- Do not read input or print anything unless the template itself is a full program with main().
- Make it efficient enough for inputs of size 10^5.
"""
        if feedback:
            prompt += f"\nYour previous attempt failed. Fix it.\n{feedback}\n"
        return extract_code(self.chat(prompt, temperature=0.2 if not feedback else 0.4))

    # ---------- MCQ ----------
    def pick_option(self, question: str, options: list[str], multi: bool) -> list[int]:
        opts = "\n".join(f"{i + 1}) {o}" for i, o in enumerate(options))
        how = "all correct option numbers separated by commas" if multi else "the single correct option number"
        prompt = (f"Answer this multiple-choice question about data structures and algorithms.\n\n{question}\n\n"
                  f"Options:\n{opts}\n\nThink briefly, then on the LAST line write: ANSWER: <{how}>")
        reply = self.chat(prompt, temperature=0.0)
        m = re.findall(r"ANSWER\s*:\s*([\d,\s]+)", reply, flags=re.I)
        nums = [int(x) for x in re.findall(r"\d+", m[-1] if m else reply.splitlines()[-1])]
        picked = [n - 1 for n in nums if 1 <= n <= len(options)]
        return picked[: (len(options) if multi else 1)] or [0]

    # ---------- stepwise / fill-in ----------
    def fill_answers(self, question: str, labels: list[str]) -> list[str]:
        boxes = "\n".join(f"{i + 1}. {lbl}" for i, lbl in enumerate(labels))
        prompt = (f"{question}\n\nGive a short exact answer for each box below (numbers or words only, "
                  f"in the format the question asks for).\n{boxes}\n\n"
                  f"Reply with exactly {len(labels)} lines in the form `<box number>: <answer>` and nothing else.")
        reply = self.chat(prompt, temperature=0.0)
        answers = [""] * len(labels)
        for line in reply.splitlines():
            m = re.match(r"\s*(\d+)\s*[:.)-]\s*(.+)", line)
            if m and 1 <= int(m.group(1)) <= len(labels):
                answers[int(m.group(1)) - 1] = m.group(2).strip().strip("`")
        return answers


def extract_code(reply: str) -> str:
    blocks = re.findall(r"```[\w+#-]*\n(.*?)```", reply, flags=re.S)
    if blocks:
        return max(blocks, key=len).strip() + "\n"
    return reply.strip() + "\n"
