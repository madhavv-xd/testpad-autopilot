# Testpad Autopilot

Works through a **Testpad (course.testpad.chitkara.edu.in)** practice module for you: runs the tutorial code blocks, answers the MCQs and fill-in questions, and submits the coding problems (Java first, then C++), then shows you your updated progress.

It ships with a hand-written, tested answer bank for **24CSE0317 – Algorithm Design & Implementation** (all 14 sections). Anything that isn't in the bank can be solved by a **free local AI model running on your own computer**, so no API key is needed.

| Section type | In the bank |
|---|---|
| Coding problems | 81 / 81 (79 in Java, 2 in C++ where Java isn't offered) |
| MCQs | 17 / 17 |
| Fill-in (stepwise) | 3 / 3 |
| Tutorials (run buttons) | all 14, handled automatically |

---

## Setup (once)

You need **Python 3.9+** and **Git**.

```bash
git clone https://github.com/<you>/testpad-autopilot.git
cd testpad-autopilot
python -m pip install -r requirements.txt
python -m playwright install chromium        # or set BROWSER_CHANNEL=chrome in .env to use your Chrome
cp .env.example .env                          # Windows: copy .env.example .env
```

Open `.env` and fill in **your own** login:

```ini
TESTPAD_USERNAME=your-roll-number-or-email
TESTPAD_PASSWORD=your-password
COURSES=Algorithm Design
```

## Run

```bash
python run.py              # do everything that isn't complete yet
python run.py --dry-run    # show what it would do, submit nothing
python run.py list         # sections + your progress + bank coverage
python run.py verify       # compile the bank on your PC against the full test cases (needs JDK / g++), submits nothing
python run.py --sections Assignment   # only the Assignments tab (Assignment 1–5, 162 coding problems)
```

The Assignments tab is listed as sections 15–19, after Learning Content. 150 of its problems pass with Testpad's own reference code (submitted via page hints). The other 12 are in the bank, because their reference code is missing, doesn't compile or fails its tests. *Unique Path III*'s stored expected outputs contradict its problem statement, so a correct solution can't match every test.

Useful options: `--sections 2,3` or `--sections Heap,Graphs`, `--limit 5`, `--headless`, `--course "Some other module"`, `--redo` (also redo items already marked complete).

**First run:** a browser window opens and signs in for you. If Testpad shows a CAPTCHA or OTP, just complete it in that window. The bot waits, and the saved session (`.browser-profile/`) means you won't have to again.

At the end you get a summary, Testpad's updated progress per section, and a log in `runs/`.

## How it answers

For each item that isn't complete yet:

1. **Bank**: the hand-solved answers in `bank/` (and anything in `bank/learned/` from earlier runs).
2. **Page hints** (`USE_PAGE_HINTS=true`): answer data Testpad itself sends to the page (MCQ keys, fill-in answers, reference code when present). For MCQs, Testpad also reveals the right option after a wrong submission, so the bot resubmits with it.
3. **Local model** (`USE_LLM=true`): asks a coding model running in **Ollama** on your machine, submits, reads Testpad's verdict, and retries with the failing test or compiler error (up to `LLM_ATTEMPTS`). Correct answers are saved to `bank/learned/`, so the next run doesn't need the model.

Everything goes through Testpad's normal buttons and judge, with a short random pause between questions.

### Turning on the local model (optional, free, no API key)

1. Install Ollama: https://ollama.com/download
2. `ollama pull qwen2.5-coder:7b` (about 4.7 GB; needs ~8 GB RAM. On a small laptop, try `qwen2.5-coder:3b` and set `OLLAMA_MODEL` to match)
3. Leave Ollama running and use `python run.py` as usual. The bot detects it automatically.

You only need this for modules that aren't in the bank.

## Other modules

Set `COURSES=` to part of the module's name as shown on your dashboard (comma-separate several). Tutorials, MCQs and fill-ins work on any module. Coding problems use the bank first, then page hints, then the local model.

To add solutions to the bank, put the code that goes in the editor's editable area in `bank/coding/<question-id>.java` (or `.cpp` / `.c`). The question id is the last part of the question's URL. For MCQs and fill-ins, add entries to `bank/answers.json`.

## Notes

- Use it only on your own account, and keep `.env` private (it's git-ignored).
- Two stored test cases for *Technical Issue With The Keyboard* contain literal `...` in the input, so no correct program can match them. If Testpad reports that problem as partially passed, that's why.
- *Heap : 2* is answered with the platform's key (`>`); the textbook answer is `>=`.
- If Testpad changes its pages, run `python run.py --dry-run` to see what still works, and open an issue with the log from `runs/`.

## For contributors

`tests/mock_testpad.py` is a small fake Testpad + Ollama for checking the bot without touching the real site:

```bash
python tests/mock_testpad.py 8765 &
TESTPAD_URL=http://127.0.0.1:8765 TESTPAD_USERNAME=user1 TESTPAD_PASSWORD=pass1 \
OLLAMA_URL=http://127.0.0.1:8765 HEADLESS=true PROFILE_DIR=.mock-profile python run.py
```

`tools/local_test.py` checks bank solutions against fixture files offline (`python tools/local_test.py <fixtures-dir>`).
