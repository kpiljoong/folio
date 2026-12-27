# Folio

An agent skill that turns source material and a purpose into the whole set of pieces one reader needs in one place: the main document in the form the venue uses, figures where a picture makes a point faster than prose, and the companions the venue calls for. Every piece is written from the same facts.

You give it four things, or it asks for them: the **material** (documents, code, data, notes), the **purpose** ("after reading, the reader will ___"), the **reader** (leadership, a team, the public, an academic audience) and the **venue** (a meeting, a pre-read, a repository, a blog, a video, a class, a community call). It finds the point once, chooses the set from what the reader will do next, draws the figures, writes and reviews each piece, and hands back one folder.

| The reader will | They get |
|---|---|
| Decide, in a meeting | A one-page pre-read with the recommendation and what would change it, the decision record ready to fill in, an agenda or slides when something is shown, a chat summary, likely questions |
| Accept a proposal (maintainers, a committee) | A review note with the conditions and the gaps found, the agenda, the decision comment to post |
| Learn a change (a team) | An explainer page, team-meeting slides with notes, a FAQ |
| Run something differently (a policy, a process) | The 3-5 decisions to make, the working rules with who checks what and when, a draft of the standing rule, a filled-in example |
| Build something | A starter kit: the contract with test cases, configs, a task order, a results template, open questions |
| Give feedback (the public) | A post with the ask first, the trade-offs in their terms, questions whose answers change the proposal, a reply to copy |
| Read it in a chat channel | A post and its thread replies as text to paste, with the full page as a link or PDF |
| Watch a video or a talk | A timed script, the screens to record or present, title, description, thumbnail text |
| Grade a talk (a class) | Slides with a spoken script in the notes, a handout, likely questions |

It writes in the language of your material, Korean or English.

## Requires

Folio plans the set; two other skill sets do the work, and Folio reads them before using them:

- [Brief](https://github.com/kpiljoong/brief) for the words: `style`, `structure`, `page`, `deck`, `doc-review` and the leadership genres.
- [figure](https://github.com/kpiljoong/figure) for the diagrams, with its render and measure checks.

Without them it still runs on its own rules and says what is missing.

## Install

**Claude Code and Codex**

```bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/brief/main/scripts/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/figure/main/scripts/install.sh | bash
curl -fsSL https://raw.githubusercontent.com/kpiljoong/folio/main/scripts/install.sh | bash
```

Each clones its repository into `~/.local/share/<name>` and links the skills into `~/.claude/skills/` and `~/.agents/skills/`. Run a command again to update. `--uninstall` removes the links; `FOLIO_DIR` and `FOLIO_TARGETS` choose other folders.

**Claude Code only, as plugins**

```
/plugin marketplace add kpiljoong/brief
/plugin install brief@brief
/plugin marketplace add kpiljoong/figure
/plugin install figure@figure
/plugin marketplace add kpiljoong/folio
/plugin install folio@folio
```

Use either the plugins or the scripts, not both.

## Usage

Hand over the material and say who it is for and what happens next:

- "Here are the team's notes. The head of product decides between the two options on Thursday; prepare the materials."
- "Three contributors start on the spike from this RFC next week. Get them started."
- "We're announcing 2.0 with a short video for our users."
- "이 메모로 12월 18일 경영회의에서 결정 받을 자료 만들어 줘."

## How it was tested

Blind comparisons: the same request from the same source, one agent with the skills and one without, the two sets shuffled and judged by two Claude and two GPT graders, one of each per task order, on whether every claim checks out, whether the set fits the reader and venue, whether the point comes first, and craft.

| Task | Source | With Folio |
|---|---|---|
| Decision for a head of product | Made-up team notes | 4-0 |
| Introducing an approved change at a team meeting | Made-up team notes | 4-0 |
| A release video for a library's users | Made-up maintainer notes | 4-0 |
| A graded 12-minute capstone talk | Made-up student notes | 4-0 |
| Maintainers deciding on an RFC at a community call | [A real draft RFC](https://github.com/rlunar/extenddb/blob/b81782f7bb8591fc5da537c896639a1c97cd2055/docs/rfcs/draft-valkey-backend.md) | 3-0, 1 tie |
| Getting three contributors started on the RFC's spike | The same RFC | 4-0 |
| A blog post asking users for feedback on the RFC | The same RFC | 7-1 over two runs |
| A management-meeting decision, in Korean | Made-up notes | 4-0 |
| A tech-blog post for a Korean library release | Made-up notes | 3-1 |

Earlier versions lost some of these, and the rules changed because of what the graders found: choosing the set from what the reader does next (the contributor kit and the feedback post), framing a decision the way the venue makes it (the community call), and never writing code with names the source does not give (the Korean post). The graders are models and each set was written once or twice, so a close result is a tie. The rules have changed since these runs, and the table was not rerun on the current version.

To run the same comparison on your own material, see [`eval/`](eval/). The files stay on your machine; the agents that write and grade send the material to their model services.

## Layout

| Path | Contents |
|---|---|
| `skills/folio/SKILL.md` | The skill |
| `skills/folio/references/forms.md` | Forms Brief does not cover: README, blog or release post, video script, paper section, starter kit, handout, chat post and thread, chat summary |
| `eval/` | Blind comparison kit for your own material |
| `scripts/check_skill.py` | Frontmatter, length and reference checks |
| `scripts/install.sh` | Links the skill for Claude Code and Codex |

## License

[MIT](LICENSE)
