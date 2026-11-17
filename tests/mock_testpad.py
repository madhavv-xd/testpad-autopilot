"""A tiny stand-in for Testpad + Ollama, for smoke-testing the bot without touching the real site.

It mimics only what the bot relies on: the login iframe, dashboard links, the JSON progress API,
page globals (question, editor, socket, isCompleted), the run/submit buttons and socket events.

    python tests/mock_testpad.py 8765
"""
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

COURSE = "6a5e644f47f5ebe5bad23bb3"
SECTIONS = [
    {"title": "Recursion -1", "items": [
        {"id": "5a4e8360d2b99733e5c16975", "type": "3", "title": "Factorial using recursion"},
        {"id": "aaaaaaaaaaaaaaaaaaaaaaaa", "type": "3", "title": "Unknown coding problem"},
    ]},
    {"title": "Heap", "items": [
        {"id": "tttttttttttttttttttttttt", "type": "5", "title": "Heap: Introduction"},
        {"id": "5a7dc881d287a634f8535ffe", "type": "1", "title": "Heap : 1"},
        {"id": "bbbbbbbbbbbbbbbbbbbbbbbb", "type": "1", "title": "Unknown MCQ"},
        {"id": "5a7dcbd9d287a634f8536019", "type": "4", "title": "Heap : 6"},
        {"id": "cccccccccccccccccccccccc", "type": "3", "title": "Already done"},
    ]},
]
DONE = {"cccccccccccccccccccccccc"}
STATE = {"logged_in": False}

JQ_SHIM = r"""
function $(sel) {
  const els = typeof sel === 'string' ? [...document.querySelectorAll(sel)] : [sel];
  const api = {
    val(v) { if (v === undefined) return els[0] && els[0].value; els.forEach(e => e.value = v); return api; },
    trigger(ev) { els.forEach(e => e.dispatchEvent(new Event(ev))); return api; },
    prop(k, v) { els.forEach(e => e[k] = v); return api; },
    hasClass(c) { return els.some(e => e.classList.contains(c)); },
    selectpicker() { return api; },
  };
  return api;
}
"""

SOCKET_SHIM = r"""
const socket = { connected: false, handlers: {}, on(n, f) { (this.handlers[n] = this.handlers[n] || []).push(f); },
  fire(n, d) { (this.handlers[n] || []).forEach(f => f(d)); } };
setTimeout(() => { socket.connected = true; }, 300);
"""


def page(body: str, script: str) -> bytes:
    return f"""<!doctype html><html><body>{body}
<a href="/logout">Logout</a>
<script>{JQ_SHIM}{SOCKET_SHIM}{script}</script></body></html>""".encode()


def coding_page(qid: str) -> bytes:
    known = qid == "5a4e8360d2b99733e5c16975"
    q = {"_id": qid, "type": "4", "title": "Factorial" if known else "Unknown", "text": "<p>Compute it.</p>",
         "questionTypeCoding": {"codeproglang": [
             {"language": "8", "codeComponents": {"head": "import java.util.*;", "body": "class Result {}", "tail": "class Main {}", "solution": ""}},
             {"language": "77", "codeComponents": {"head": "", "body": "", "tail": "", "solution": ""}}],
             "testCase": [{"codeproginputparams": "2\n4\n3", "codeprogexpectedoutput": "24\n6"}]},
         "questionTypeMCQ": None}
    script = f"""
let question = {json.dumps(q)};
let isCompleted = false;
let cachedResult = {{}};
const editor = {{ v: '', getValue() {{ return this.v; }}, setValue(x) {{ this.v = x; }} }};
function compileHandler(d) {{ document.getElementById('res').innerText = JSON.stringify(d); }}
socket.on('compile', compileHandler);
document.getElementById('executeProgram').onclick = () => {{
  const lang = document.getElementById('progLang').value;
  const ok = ({str(known).lower()} && lang === '8' && editor.getValue().includes('factorial')) || editor.getValue().includes('LLM_OK');
  setTimeout(() => {{
    socket.fire('compile', {{ errors: '', outputArray: [{{ userOutput: ok ? '24\\n6' : 'nope', testCasePassed: ok }}] }});
    if (ok) {{ isCompleted = true; socket.fire('completion_status', {{ isCompleted: true }}); }}
  }}, 300);
}};
"""
    body = """<select id="progLang"><option value="7">C</option><option value="77">C++</option><option value="8">Java</option></select>
<input type="button" id="executeProgram" value="run"><pre id="res"></pre>"""
    return page(body, script)


def mcq_page(qid: str) -> bytes:
    q = {"_id": qid, "type": "1", "title": "MCQ", "text": "<p>Pick one</p>",
         "questionTypeCoding": {"codeproglang": [], "testCase": []},
         "questionTypeMCQ": {"options": ["a", "b", "c", "d"], "correctAnswers": [1]}}
    radios = "".join(f'<input type="radio" name="chk" value="chkOpt{i}">' for i in range(1, 5))
    script = f"""
let question = {json.dumps(q)};
let isCompleted = false;
document.getElementById('executeMCQ').onclick = () => {{
  const v = document.querySelector("input[name='chk']:checked").value;
  setTimeout(() => {{
    socket.fire('getmcqresult', {{ result: [1] }});
    if (v === 'chkOpt2') {{ isCompleted = true; socket.fire('completion_status', {{ isCompleted: true }}); }}
  }}, 200);
}};
"""
    return page(radios + '<input type="button" id="executeMCQ" value="submit">', script)


def stepwise_page(qid: str) -> bytes:
    exp = ["No", "Yes", "No", "Yes", "No"]
    q = {"_id": qid, "type": "5", "title": "Heap : 6", "text": "<p>Yes/No</p>",
         "questionTypeCoding": {"codeproglang": [], "testCase": [{"codeproginputparams": f"case {i}", "codeprogexpectedoutput": e} for i, e in enumerate(exp)]},
         "questionTypeMCQ": {"options": [], "correctAnswers": []}}
    boxes = "".join(f'<textarea id="txtOutput{i}"></textarea>' for i in range(5))
    script = f"""
let question = {json.dumps(q)};
let isCompleted = false;
document.getElementById('executeProgram').onclick = () => {{
  const exp = {json.dumps(exp)};
  const passed = exp.filter((e, i) => document.getElementById('txtOutput' + i).value === e).length;
  setTimeout(() => {{
    socket.fire('compile', {{ totalTestCases: 5, testCasePassed: passed }});
    if (passed === 5) {{ isCompleted = true; socket.fire('completion_status', {{ isCompleted: true }}); }}
  }}, 200);
}};
"""
    return page(boxes + '<input type="button" id="executeProgram" value="submit">', script)


def tutorial_page() -> bytes:
    blocks = ""
    for i in range(2):
        blocks += (f'<button class="tablinks{i} lang-code-7 active">C</button><button class="tablinks{i} lang-code-8">Java</button>'
                   f'<a class="btn execute_button" id="executeProgram{i}">run</a><textarea id="output{i}"></textarea>')
    script = """
var isCompleted = "false";
const ran = new Set();
document.querySelectorAll('a.execute_button').forEach(b => b.onclick = () => {
  const i = b.id.replace('executeProgram', '');
  b.classList.add('inactiveLink'); b.innerText = 'running';
  setTimeout(() => {
    b.classList.remove('inactiveLink'); b.innerText = 'run';
    document.getElementById('output' + i).value = i === '1' ? 'Contact support team :-(' : 'Element found';
    ran.add(i);
    if (ran.size === 2) { isCompleted = true; socket.fire('completion_status', { isCompleted: true }); }
  }, 400);
});
"""
    return page(blocks, script)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="text/html", headers=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body if isinstance(body, bytes) else body.encode())

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/api/tags":
            return self.send(200, json.dumps({"models": [{"name": "qwen2.5-coder:7b"}]}), "application/json")
        if p == "/":
            return self.send(200, '<html><body><iframe id="loginIframe" src="/login-frame"></iframe></body></html>')
        if p == "/login-frame":
            return self.send(200, '<form method="post" action="/do-login"><input type="text" name="email">'
                                  '<input type="password" name="password"><button type="submit">Login</button></form>')
        if not STATE["logged_in"]:
            return self.send(302, "", headers={"Location": "/"})
        if p == "/user-dashboard":
            return self.send(200, f'<a href="/attempt/attempttutorial/{COURSE}/x">24CSE0317- Algorithm Design &amp; Implementation</a>'
                                  f'<a href="/attempt/attempttutorial/0123456789abcdef01234567/x">Some Other Course</a><a href="/logout">Logout</a>')
        m = re.match(r"/api/user-dashboard/segmentTitle/(\w+)/(\d+)", p)
        if m:
            i = int(m.group(2))
            if i >= len(SECTIONS):
                return self.send(200, "", "application/json")
            s = SECTIONS[i]
            return self.send(200, json.dumps({"titles": [{"_id": t["id"], "type": t["type"], "title": t["title"]} for t in s["items"]],
                                              "segmentData": {"title": s["title"]}}), "application/json")
        m = re.match(r"/api/user-dashboard/(\w+)/(\d+)", p)
        if m:
            i = int(m.group(2))
            s = SECTIONS[i] if i < len(SECTIONS) else {"items": []}
            return self.send(200, json.dumps({"result": [{"_id": t["id"], "type": t["type"], "userAnswer": {"completed": t["id"] in DONE}} for t in s["items"]]}), "application/json")
        m = re.match(r"/attempt/attempt(tutorial|question)/\w+/(\w+)", p)
        if m:
            kind, qid = m.groups()
            if kind == "tutorial":
                return self.send(200, tutorial_page())
            t = next(t for s in SECTIONS for t in s["items"] if t["id"] == qid)
            return self.send(200, {"3": coding_page, "1": mcq_page, "4": stepwise_page}[t["type"]](qid))
        self.send(404, "not found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode()
        if self.path == "/do-login":
            STATE["logged_in"] = "email=user1" in raw and "password=pass1" in raw
            return self.send(200, "<script>parent.location='/user-dashboard'</script>")
        if self.path == "/api/chat":
            reply = "Here you go:\n```java\nclass Result { /* LLM_OK */ }\n```"
            return self.send(200, json.dumps({"message": {"content": reply}}), "application/json")
        self.send(404, "")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
