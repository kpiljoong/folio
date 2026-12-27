# Evaluating folio on your own material

`folio_eval.py` runs a blind comparison on your own material. The files stay in a work folder on your machine, but the agents that write and grade send the material to their model services: Anthropic, and OpenAI if you turn Codex on. For each task, one agent works with the skills (folio, Brief, figure) and one without, from the same sources and the same request. The two sets are shuffled into A and B, screenshotted, graded by Claude (and Codex, if turned on) twice, once reading A first and once B first, and unblinded into a report.

## Get the skills

Install the three skill sets (see the main README). The install scripts put them side by side in `~/.local/share/folio`, `~/.local/share/brief` and `~/.local/share/figure`, which is where the script looks:

```bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/brief/main/scripts/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/figure/main/scripts/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/folio/main/scripts/install.sh | bash
```

Cloning the three repositories into one folder works the same way. Elsewhere, set the paths under `skills` in `tasks.json`. Both sides are barred from the Skill tool, so installed skills do not leak into the run without skills.

## Run

Needs Python 3.9+, the Claude Code CLI (`claude`) signed in, and Chrome for screenshots (optional). Codex CLI is optional.

```bash
python3 ~/.local/share/folio/eval/folio_eval.py init ~/folio-eval
# edit ~/folio-eval/tasks.json: one entry per task
python3 ~/.local/share/folio/eval/folio_eval.py run ~/folio-eval
open ~/folio-eval/report.html
```

A task is the material, and the request as you would make it, naming the reader, the purpose and the venue:

```json
{
  "id": "t1",
  "sources": ["/path/to/hold-expiry-notes.md", "/path/to/load-test-results/"],
  "ask": "The head of product decides between the team's proposal and option B before 1 Dec. Prepare the materials for that decision.",
  "language": "English",
  "views": ["desktop"]
}
```

`views` lists the screens the reader will use: `desktop`, `phone`, `dark`. Screenshots and grading cover only those; leave it out for desktop only. Add `phone` when the reader opens it on a phone (a link in chat, a one-pager, a public page).

To compare against an earlier version instead of no skills, add `"base"` beside `"tasks"`, naming a commit for each skill to roll back: `"base": {"folio": "<commit>"}`. The base side then runs with that commit of folio and the current Brief and figure. The commit must be in the installed clone (`git -C ~/.local/share/folio cat-file -t <commit>` prints `commit`).

Each run takes a few minutes without the skills and 5-30 or more with them (`"author_timeout_min"` stops one, default 60), so `"parallel"` (runs at once, default 2) sets most of the wait; 4 is fine on most plans. Each author folder's `DONE` file and the report show how long its run took. Test only the tasks you need to check, and repeat one only when the result is close.

Two to four tasks with different readers (leadership, the team, an outside audience) say more than one. Slides are read best as PDF; data and logs as text, CSV or Markdown.

Keep the work folder outside the skill folders and outside any repository: it holds copies of your material, the outputs and the grader reports. The script refuses a work folder inside them.

## Steps

`run` does these in order; each can be run alone, and `author` keeps runs already done unless the task, its sources or the skills changed; then it runs them again and moves the earlier ones to `authors-old/`.

| Step | What it does | Output |
|---|---|---|
| `author` | Two `claude -p` runs per task, with and without the skills | `authors/<id>-skill/out`, `authors/<id>-base/out` |
| `blind` | Shuffles into A and B, removes names that would reveal the side, writes the grader brief | `blind/`, `KEY.json` (outside `blind/`) |
| `shoot` | Screenshots of the main HTML file on the task's `views` (desktop by default), the rest on desktop, Markdown rendered | `blind/*.png` |
| `grade` | Claude and Codex graders, each once with A read first and once with B first (task order reversed too), read-only | `grades/*.txt` |
| `report` | Counts the `RESULT` lines and unblinds them | `report.html`, `summary.json` |

`prompts` prints the author and grader prompts, to run them by hand in an interactive session instead.

## Reading the result

Ties and split verdicts are common on a single run; repeat a task (a new id with the same request) before trusting a close result. Read the grader reports, not just the counts: the factual errors they list are the most useful part, for either side.

The graders send the material to the same services as the authors (Claude, and OpenAI if Codex is on). Leave Codex off in `tasks.json` if the material should not go there.
