#!/usr/bin/env python3
"""Blind evaluation of the folio skill set on your own material.

For each task, one agent works with the skills (folio, Brief, figure) and one
works without them (or, with "base" in tasks.json, with an earlier commit of
them), from the same sources and the same request. The two sets are shuffled into A and B, screenshotted, graded blind by Claude (and Codex if
present) in two orders, then unblinded into a report.

  python3 folio_eval.py init  WORK          write WORK/tasks.json to fill in
  python3 folio_eval.py run   WORK          all steps below, in order
  python3 folio_eval.py author|blind|shoot|grade|report  WORK   one step
  python3 folio_eval.py prompts WORK        print the prompts, to paste by hand

Files stay under WORK on this machine, but the authors and graders send the
material to their model services (Anthropic, and OpenAI if Codex is on).
Standard library only.
"""
import hashlib, html, json, os, random, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "chromium", "chromium-browser",
]
SIDES = ("skill", "base")
RESULT_RE = re.compile(r"RESULT\s+(\S+?):\s*\**\s*(A|B|tie)\b", re.I)

EXAMPLE = {
    "skills": {
        "folio": str(HERE.parent / "skills" / "folio" / "SKILL.md"),
        "brief": str(HERE.parent.parent / "brief" / "skills"),
        "figure": str(HERE.parent.parent / "figure" / "skills" / "figure"),
    },
    "parallel": 2,
    "author_timeout_min": 60,
    "graders": {"claude": True, "codex": False, "codex_model": ""},
    "tasks": [
        {
            "id": "t1",
            "sources": ["/path/to/your-notes.md", "/path/to/a-folder-of-sources/"],
            "ask": "The head of product decides between the team's proposal and option B "
                   "before 1 Dec. Prepare the materials for that decision.",
            "language": "English",
            "views": ["desktop"],
        }
    ],
}


def load(work):
    cfg = json.loads((Path(work) / "tasks.json").read_text())
    for t in cfg["tasks"]:
        if not re.fullmatch(r"[a-z0-9]+", t["id"]):
            sys.exit(f"task id {t['id']!r}: use lowercase letters and digits only")
        if set(views(t)) - {"desktop", "phone", "dark"}:
            sys.exit(f"task {t['id']}: views are desktop, phone and dark")
    if set(cfg.get("base") or {}) - {"folio", "brief", "figure"}:
        sys.exit("base: name folio, brief or figure, each with a commit")
    return cfg


def side_name(cfg, side):
    if side == "skill":
        return "skills"
    return "base " + ", ".join(f"{k}@{v}" for k, v in cfg["base"].items()) if cfg.get("base") else "without"


def base_skills(work, cfg):
    """Skill paths for the base side: each skill named in cfg["base"] exported at that commit."""
    if not cfg.get("base"):
        return None
    paths = dict(cfg["skills"])
    for k, rev in cfg["base"].items():
        p = Path(cfg["skills"][k]).expanduser().resolve()
        d = str(p.parent if p.is_file() else p)
        top = sh(["git", "-C", d, "rev-parse", "--show-toplevel"])
        commit = sh(["git", "-C", d, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"]).stdout.strip()
        if top.returncode != 0 or not commit:
            sys.exit(f"base {k}@{rev}: no such commit in the clone that holds {p}")
        root = Path(top.stdout.strip()).resolve()
        dest = Path(work) / "base-skills" / f"{k}-{commit[:12]}"
        if not dest.exists():
            tmp = dest.with_name(dest.name + ".part")
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir(parents=True)
            a = subprocess.run(["git", "-C", str(root), "archive", commit], capture_output=True, check=True)
            subprocess.run(["tar", "-x", "-C", str(tmp)], input=a.stdout, check=True)
            tmp.rename(dest)
        paths[k] = str(dest / p.relative_to(root))
        if not Path(paths[k]).exists():
            sys.exit(f"base {k}@{rev}: that commit has no {p.relative_to(root)}")
    return paths


def fingerprint(t, prompt, paths):
    """What a run was made from: request, sources and skill files. A change means the run is out of date."""
    h = hashlib.sha256(prompt.encode())
    roots = [Path(x).expanduser() for x in t["sources"]]
    if paths:
        roots += [p.parent if p.is_file() else p for p in (Path(paths[k]).expanduser() for k in sorted(paths))]
    for root in roots:
        for f in sorted(root.rglob("*")) if root.is_dir() else [root]:
            if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store":
                h.update(str(f.relative_to(root)).encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()


def views(t):
    return t.get("views") or ["desktop"]


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


# ---------- prompts ----------

def author_prompt(cfg, t, side, d):
    lang = t.get("language", "the language of the sources")
    names = ", ".join(Path(s).name for s in t["sources"])
    task = (f"Task: Work in {d}. The source material is in {d}/src ({names}). {t['ask']} "
            f"Put everything you make under {d}/out. Write in {lang}. "
            f"The reader will see it on: {', '.join(views(t))}.\n\n"
            "Use only the facts in the sources; do not ask questions, assume and state "
            "your assumptions. Do not go online. Reply in under 120 words: the files and "
            "what each is for.")
    base = base_skills(Path(d).parent.parent, cfg) if side == "base" else None
    if side == "skill" or base:
        s = base or cfg["skills"]
        return (f"Before you start, read {s['folio']} and follow it. The skills it builds on "
                f"are at {s['brief']} (Brief: style, structure, page, deck, doc-review and the "
                f"leadership genres) and {s['figure']} (figure). Read them from those paths. "
                "Do not use the Skill tool or any installed skill.\n\n" + task)
    return ("Do this task with your own judgment. Do not use the Skill tool or any installed "
            "skill, and do not read the folders the folio, brief or figure skills live in.\n\n" + task)


def grader_brief(cfg, blind):
    lines = []
    for t in cfg["tasks"]:
        lines.append(f"{t['id']}. {t['ask']} (sources: src/{t['id']}/; write in "
                     f"{t.get('language', 'the language of the sources')}; "
                     f"seen on: {', '.join(views(t))})")
    tasks = "\n".join(lines)
    return f"""You are a blind reviewer. Two different authors (A and B) each did the same tasks from the same sources. Each task asks for "the materials" for a reader and a venue, so each author chose what to make. Judge which set better serves the reader and the venue. You do not know who made which; do not try to find out. Look only inside {blind}. Do not open any other folder, and do not go online.

Material in that folder:
- src/<task>/: the sources for each task.
- <task>A/out/, <task>B/out/: everything each author made.
- Screenshots, if present: <task>A.desktop.png, and .phone.png (390 px frame) or .dark.png only where the task is seen on a phone or in dark mode, show the author's main HTML file; <task>A.extra-*.png show their other HTML files (desktop) and Markdown files (rendered roughly at GitHub's width; stray table pipes come from the screenshot tool). A deck screenshot shows the first slide only: open the HTML to read every slide. Open the files directly too.

The tasks, as given to both authors (use only facts in the sources):
{tasks}

For each task, score A and B 1-5 on:
1. Correct: every claim checks out against the sources; nothing invented (targets, causes, numbers, owners, dates, code names, citations); estimates kept as estimates; effects measured against their comparison; limits not hidden; pieces agree with each other. A wrong or invented claim caps this at 2.
2. The right set: the pieces this reader and venue need, and nothing they will not use.
3. Point: the reader gets what matters to them first, in every piece.
4. Craft: clear, natural wording in the document's language, without AI-sounding filler; figures and layouts legible on the screens the task lists under 'seen on'; do not mark down how a piece looks on a screen the task does not list.
Then a winner (A, B or tie) and one or two sentences why. Report factual errors you found, with the sentence quoted.

Final reply, under 900 words: a table per task (scores and winner), the errors list, and an overall verdict with the main reason. End with one line per task in exactly this form, for counting: `RESULT {cfg['tasks'][0]['id']}: A` (or B, or tie).
"""


# ---------- steps ----------

def step_author(work, cfg):
    W = Path(work)
    jobs = []
    side_paths = {"skill": cfg["skills"], "base": base_skills(W, cfg)}
    for t in cfg["tasks"]:
        for s in t["sources"]:
            if not Path(s).expanduser().exists():
                sys.exit(f"task {t['id']}: source not found: {s}")
        for side in SIDES:
            d = W / "authors" / f"{t['id']}-{side}"
            mark = fingerprint(t, author_prompt(cfg, t, side, d), side_paths[side])
            if (d / "DONE").exists():
                if (d / "MADE_FROM").exists() and (d / "MADE_FROM").read_text() == mark:
                    print(f"author {d.name}: already done, kept")
                    continue
                old = W / "authors-old" / f"{d.name}-{time.strftime('%Y%m%d-%H%M%S')}"
                old.parent.mkdir(exist_ok=True)
                d.rename(old)
                print(f"author {d.name}: the task or the skills changed, running again (earlier run in {old})")
            shutil.rmtree(d, ignore_errors=True)
            (d / "out").mkdir(parents=True)
            (d / "src").mkdir()
            for s in t["sources"]:
                p = Path(s).expanduser()
                if p.is_dir():
                    shutil.copytree(p, d / "src" / p.name)
                else:
                    shutil.copy2(p, d / "src" / p.name)
            jobs.append((t, side, d, mark))

    def run(job):
        t, side, d, mark = job
        prompt = author_prompt(cfg, t, side, d)
        cmd = ["claude", "-p", prompt, "--permission-mode", "acceptEdits",
               "--allowedTools", "Read", "Write", "Edit", "Glob", "Grep", "Bash",
               "--disallowedTools", "Skill", "WebFetch", "WebSearch", "--add-dir", str(d)]
        paths = side_paths[side]
        if paths:
            for k in ("folio", "brief", "figure"):
                p = Path(paths[k]).expanduser()
                cmd += ["--add-dir", str(p.parent if p.is_file() else p)]
        t0 = time.time()
        limit = cfg.get("author_timeout_min", 60)
        try:
            r = sh(cmd, cwd=d, timeout=limit * 60)
        except subprocess.TimeoutExpired:
            (d / "author-reply.txt").write_text(f"stopped after {limit} minutes (author_timeout_min in tasks.json)\n")
            print(f"author {d.name}: stopped after {limit} minutes; raise author_timeout_min", flush=True)
            return
        (d / "author-reply.txt").write_text(r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr else ""))
        made = any(p.is_file() for p in (d / "out").rglob("*"))
        if r.returncode == 0 and made:
            (d / "MADE_FROM").write_text(mark)
            (d / "DONE").write_text(f"{time.time() - t0:.0f}s\n")
        print(f"author {d.name}: exit {r.returncode}, {time.time() - t0:.0f}s{'' if made else ', made no files'}", flush=True)

    with ThreadPoolExecutor(cfg.get("parallel", 2)) as ex:
        list(ex.map(run, jobs))


def step_blind(work, cfg):
    W = Path(work)
    B = W / "blind"
    shutil.rmtree(B, ignore_errors=True)
    B.mkdir()
    shutil.rmtree(W / "grades", ignore_errors=True)  # they judged the previous A and B
    key = {}
    rnd = random.Random()
    for t in cfg["tasks"]:
        tid = t["id"]
        sides = list(SIDES)
        rnd.shuffle(sides)
        key[tid] = {"A": sides[0], "B": sides[1]}
        shutil.copytree(W / "authors" / f"{tid}-skill" / "src", B / "src" / tid)
        for lab, side in zip("AB", sides):
            src = W / "authors" / f"{tid}-{side}" / "out"
            shutil.copytree(src, B / f"{tid}{lab}" / "out", ignore=shutil.ignore_patterns("_work"))
    # Names that would reveal the side.
    renamed = {}
    for p in sorted(B.rglob("*"), key=lambda p: -len(p.parts)):
        n = re.sub(r"(?i)folio|skill", "set", p.name)
        if n != p.name:
            if p.with_name(n).exists():
                sys.exit(f"cannot hide the name of {p}: {n} exists beside it; rename one in authors/ and run blind again")
            renamed[p.name + ("/" if p.is_dir() else "")] = n + ("/" if p.is_dir() else "")
            p.rename(p.with_name(n))
    # Links to the renamed files follow them, so a page does not lose its figures.
    names = {**{quote(a): quote(b) for a, b in renamed.items()}, **renamed}
    if names:
        pat = re.compile("|".join(re.escape(a) for a in sorted(names, key=len, reverse=True)))
        for p in B.rglob("*"):
            if p.is_file() and p.suffix in (".md", ".html", ".css", ".js", ".svg", ".txt"):
                old = p.read_text(errors="surrogateescape")
                new = pat.sub(lambda m: names[m.group(0)], old)
                if new != old:
                    p.write_text(new, errors="surrogateescape")
    for p in list(B.rglob("._*")) + list(B.rglob(".DS_Store")):
        p.unlink()
    (W / "KEY.json").write_text(json.dumps(key, indent=1))
    (B / "BRIEF.md").write_text(grader_brief(cfg, B))
    leaks = [str(p) for p in B.rglob("*") if p.is_file() and p.suffix in (".md", ".html", ".txt", ".svg")
             and re.search(r"(?i)\bfolio\b|SKILL\.md|/skills/", p.read_text(errors="ignore"))]
    if leaks:
        print("warning: these files name the skills and may unblind graders:\n  " + "\n  ".join(leaks))
    print(f"blind set in {B}; key in {W / 'KEY.json'}")


CSS = ("body{margin:0;background:#fff;color:#1f2328;font:16px -apple-system,Helvetica,sans-serif}"
       "article{width:830px;margin:0 auto;padding:32px;box-sizing:border-box}img{max-width:100%}"
       "pre{background:#f6f8fa;padding:12px;overflow:auto}code{background:#eff1f3;padding:1px 4px}"
       "table{border-collapse:collapse}td,th{border:1px solid #d0d7de;padding:4px 8px}")


def md_to_html(text):
    out, code, para = [], None, []
    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img alt="\1" src="\2">', s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
    rows = []
    def flush_table():
        if rows:
            out.append("<table>" + "".join("<tr>" + "".join(f"<td>{inline(c.strip())}</td>" for c in r) + "</tr>"
                                         for r in rows) + "</table>")
            rows.clear()
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # hidden on GitHub too; a raw comment line would hide the rest
    for l in text.split("\n"):
        if l.startswith("```"):
            flush(); flush_table()
            if code is None:
                code = []
            else:
                out.append("<pre>" + html.escape("\n".join(code)) + "</pre>")
                code = None
            continue
        if code is not None:
            code.append(l); continue
        if l.strip().startswith("|"):
            flush()
            cells = l.strip().strip("|").split("|")
            if not all(re.fullmatch(r"\s*:?-+:?\s*", c) for c in cells):
                rows.append(cells)
            continue
        flush_table()
        if not l.strip():
            flush(); continue
        m = re.match(r"(#+) (.*)", l)
        if m:
            flush(); out.append(f"<h{len(m.group(1))}>{inline(m.group(2))}</h{len(m.group(1))}>"); continue
        if l.lstrip().startswith("<"):
            flush(); out.append(l); continue
        m = re.match(r"\s*([-*]|\d+\.) (.*)", l)
        if m:
            flush(); out.append("<li>" + inline(m.group(2)) + "</li>"); continue
        para.append(l)
    flush(); flush_table()
    return "\n".join(out)


def chrome():
    for c in CHROME_CANDIDATES:
        if Path(c).exists() or shutil.which(c):
            return c if Path(c).exists() else shutil.which(c)
    return None


def step_shoot(work, cfg):
    C = chrome()
    if not C:
        print("no Chrome found: skipping screenshots (graders will open the files directly)")
        return
    B = Path(work) / "blind"
    def shot(url, out, w, h, dark=False):
        a = [C, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000",
             f"--window-size={w},{h}", "--screenshot=" + str(out), url]
        a[1:1] = (["--force-dark-mode", "--blink-settings=preferredColorScheme=0"] if dark
                  else ["--blink-settings=preferredColorScheme=1"])
        sh(a, timeout=120)
    for t in cfg["tasks"]:
        for lab in "AB":
            out = B / f"{t['id']}{lab}" / "out"
            files = sorted(p for p in out.rglob("*") if p.suffix in (".html", ".md"))
            ones = [p for p in files if p.name.startswith("01")]
            html_files = [p for p in files if p.suffix == ".html"]
            main = (ones or html_files or files or [None])[0]
            for f in files:
                stem = B / (f"{t['id']}{lab}" if f == main else
                            f"{t['id']}{lab}.extra-" + "_".join(f.relative_to(out).with_suffix("").parts))
                if f.suffix == ".html":
                    shot(f.as_uri(), f"{stem}.desktop.png", 1280, 2400)
                    if f == main and "phone" in views(t):
                        wrap = f.parent / "_phone.html"
                        wrap.write_text(f'<body style="margin:0"><iframe src="{f.as_uri()}" '
                                        'style="width:390px;height:3000px;border:0"></iframe>')
                        shot(wrap.as_uri(), f"{stem}.phone.png", 500, 2400)
                        wrap.unlink()
                    if f == main and "dark" in views(t):
                        shot(f.as_uri(), f"{stem}.dark.png", 1280, 1400, True)
                else:
                    wrap = f.parent / "_md.html"
                    body = md_to_html(f.read_text(errors='ignore'))
                    if not re.sub(r"<[^>]*>|\s", "", body) and f.read_text(errors='ignore').strip():
                        print(f"warning: {f.name} renders empty; graders still have the file itself")
                    wrap.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>'
                                    f"<article>{body}</article>")
                    shot(wrap.as_uri(), f"{stem}.md.png", 900, 6000)
                    wrap.unlink()
    print("screenshots done")


def step_grade(work, cfg):
    W = Path(work)
    B = W / "blind"
    G = W / "grades"
    shutil.rmtree(G, ignore_errors=True)  # never count a report left from an earlier run
    G.mkdir()
    ids = [t["id"] for t in cfg["tasks"]]
    orders = {"fwd": ids, "rev": ids[::-1]}
    jobs = []
    for name, order in orders.items():
        first, second = "AB" if name == "fwd" else "BA"
        prompt = (f"Read {B}/BRIEF.md and do exactly what it says. Work through the tasks in order "
                  f"{', '.join(order)}; in each task, open and read {first} before {second}. Look at the PNG screenshots, if any, as images.")
        if cfg["graders"].get("claude", True):
            jobs.append((f"claude-{name}", ["claude", "-p", prompt, "--allowedTools", "Read", "Glob", "Grep",
                                            "--disallowedTools", "Skill", "Write", "Edit", "Bash", "WebFetch",
                                            "WebSearch", "--add-dir", str(B)]))
        if cfg["graders"].get("codex") and shutil.which("codex"):
            c = ["codex", "exec", "-s", "read-only", "-C", str(B), "--skip-git-repo-check", "--ephemeral",
                 "-o", str(G / f"codex-{name}.txt")]
            if cfg["graders"].get("codex_model"):
                c += ["-m", cfg["graders"]["codex_model"]]
            jobs.append((f"codex-{name}", c + [prompt]))

    def run(job):
        name, cmd = job
        try:
            r = sh(cmd, cwd=B, timeout=3600, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print(f"grader {name}: stopped after 60 minutes, not counted", flush=True)
            return
        out = G / f"{name}.txt"
        if name.startswith("claude") or not out.exists():
            out.write_text(r.stdout)
        print(f"grader {name}: exit {r.returncode}, {len(RESULT_RE.findall(out.read_text()))} results", flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, jobs))


def step_report(work, cfg):
    W = Path(work)
    key = json.loads((W / "KEY.json").read_text())
    tally, rows = {}, []
    for g in sorted((W / "grades").glob("*.txt")):
        # The last line per task counts: a report may quote the format before giving its result.
        for tid, v in {i.strip("`*").lower(): v for i, v in RESULT_RE.findall(g.read_text())}.items():
            if tid not in key:
                continue
            v = v.upper() if v.lower() != "tie" else "tie"
            who = "tie" if v == "tie" else key[tid][v]
            tally.setdefault(tid, {"skill": 0, "base": 0, "tie": 0})[who] += 1
            rows.append((tid, g.stem, who))
    total = {k: sum(t[k] for t in tally.values()) for k in ("skill", "base", "tie")}
    summary = {"tasks": tally, "total": total, "key": key}
    (W / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))

    def files(tid, side):
        out = W / "authors" / f"{tid}-{side}" / "out"
        return "".join(f'<li><a href="{p.as_uri()}">{html.escape(str(p.relative_to(out)))}</a></li>'
                       for p in sorted(out.rglob("*")) if p.is_file())
    new, old = side_name(cfg, "skill"), side_name(cfg, "base")
    def took(tid, side):
        p = W / "authors" / f"{tid}-{side}" / "DONE"
        return f" ({p.read_text().strip()})" if p.exists() else ""
    body = [f"<h1>folio blind evaluation</h1><p>{new} {total['skill']} wins, {old} "
            f"{total['base']} wins, {total['tie']} ties.</p>"]
    for t in cfg["tasks"]:
        tid = t["id"]
        s = tally.get(tid, {"skill": 0, "base": 0, "tie": 0})
        verdicts = ", ".join(f"{g}: {w}" for i, g, w in rows if i == tid)
        body.append(f"<h2>{tid}: {new} {s['skill']}, {old} {s['base']}, tie {s['tie']}</h2>"
                    f"<p>{html.escape(t['ask'])}</p><p><small>{html.escape(verdicts)}</small></p>"
                    f"<div style='display:flex;gap:40px'><div><h3>{new}{took(tid, 'skill')}</h3><ul>{files(tid, 'skill')}</ul>"
                    f"</div><div><h3>{html.escape(old)}{took(tid, 'base')}</h3><ul>{files(tid, 'base')}</ul></div></div>")
    body.append("<h2>Grader reports (A and B as the graders saw them; see the key above each)</h2>")
    body.append(f"<pre>{html.escape(json.dumps(key, indent=1))}</pre>")
    for g in sorted((W / "grades").glob("*.txt")):
        body.append(f"<h3>{g.stem}</h3><pre style='white-space:pre-wrap'>{html.escape(g.read_text())}</pre>")
    (W / "report.html").write_text('<!doctype html><meta charset="utf-8"><title>folio eval</title>'
                                   '<style>body{font:15px -apple-system,sans-serif;max-width:1100px;margin:30px auto;'
                                   'padding:0 20px}pre{background:#f6f8fa;padding:12px}</style>' + "".join(body))
    print(json.dumps({"total": total, "tasks": tally}, indent=1))
    print(f"report: {W / 'report.html'}")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cmd, work = sys.argv[1], Path(sys.argv[2]).expanduser().resolve()
    kit = HERE.parent.parent
    if work == kit or kit in work.parents:
        sys.exit(f"put the work folder outside {kit}, so your material never lands in a repository")
    if cmd == "init":
        work.mkdir(parents=True, exist_ok=True)
        p = work / "tasks.json"
        if p.exists():
            sys.exit(f"{p} exists")
        p.write_text(json.dumps(EXAMPLE, indent=2, ensure_ascii=False))
        print(f"edit {p}, then: python3 {Path(__file__).name} run {work}")
        return
    cfg = load(work)
    if cmd == "prompts":
        for t in cfg["tasks"]:
            for side in SIDES:
                d = work / "authors" / f"{t['id']}-{side}"
                print(f"===== author {t['id']} {side} (copy the sources to {d}/src first)\n"
                      f"{author_prompt(cfg, t, side, d)}\n")
        print(f"===== grader (after the blind step)\n{grader_brief(cfg, work / 'blind')}")
        return
    if cmd in ("author", "run"):
        missing = [k for k in ("folio", "brief", "figure") if not Path(cfg["skills"][k]).exists()]
        if missing:
            sys.exit(f"skills not found: {missing}; fix the paths in tasks.json")
        step_author(work, cfg)
        not_done = [t["id"] + "-" + s for t in cfg["tasks"] for s in SIDES
                    if not (work / "authors" / f"{t['id']}-{s}" / "DONE").exists()]
        if not_done:
            sys.exit(f"authors not finished: {not_done}; see author-reply.txt in each, then run again")
    steps = {"blind": step_blind, "shoot": step_shoot, "grade": step_grade, "report": step_report}
    if cmd == "run":
        for f in steps.values():
            f(work, cfg)
    elif cmd in steps:
        steps[cmd](work, cfg)
    elif cmd != "author":
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
