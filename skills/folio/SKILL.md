---
name: folio
description: Turn source material and a purpose into a finished set of pieces for one reader and one venue - the main document in the form the venue needs, figures where a picture makes a point faster than prose, and the companions the venue calls for (a chat summary, speaker notes, likely questions, a video script with its screens, alt text, references). For any reader - leadership, a team, the public, a class or committee - using the Brief writing skills for the words and the figure skill for the diagrams. Use for requests like "turn this into something I can present", "prepare the materials for the meeting", "make a package to introduce this to the team", "materials for a talk or a video", "explain this project to my professor", "자료 만들어줘", "발표 자료 일체", "팀에 소개할 자료", "경영진 설명 자료", "유튜브 발표 대본까지".
---

# Folio

Goal: the person hands over material and a purpose, and gets back everything the venue needs, each piece finished, all of them saying the same thing.

Folio decides what to make and in what order. The words follow the Brief skills (`style`, `structure`, `page`, `deck`, `doc-review` and the leadership genres) and the diagrams follow the `figure` skill. **Read each of those skills before using it, and follow it.** Installed with their scripts they sit beside this skill (`~/.claude/skills/style/SKILL.md`, `~/.claude/skills/figure/SKILL.md`, or under `~/.agents/skills`); as Claude Code plugins they are `brief:style`, `figure:figure` and so on. If one is not installed, say so in one line and follow the rules here and in `references/forms.md`. Where they differ from this file on what to make, which screens to check or how to show a gap, this file wins.

## 1. Pin down four things (Must)

1. **Material:** what the source is (documents, code, data, notes). Read all of it before planning.
2. **Purpose:** one sentence, "after reading or watching, the reader will ___". Decide, understand, use, approve, change something in their work, cite.
3. **Reader:** one of the Brief readers (leadership, a team, the public, an academic audience), and who exactly.
4. **Venue:** where it is met: a meeting screen, a pre-read, a repository, a blog, a recorded video, a talk, a class, a paper.

If any of the four is missing and the answer would change what you make, ask in one short message before starting, with your best guess for each so the person can just confirm. If you cannot ask, take the most likely answer and state it at the top of the reply.

## 2. Find the point (Must)

Build the argument or explanation with `structure` before making anything: the governing thought, 3-5 key lines, the support for each, and the headline test. Every piece in the set carries this same point. Note what the material does not answer; those become open questions, never invented facts.

If the purpose cannot be met by the material (the case does not hold, the numbers are missing), say so to the person before making anything persuasive.

## 3. Choose the set (Must)

Choose from the purpose's verb, then the venue. Ask what the reader will do right after reading, and give them the thing they do it with:

- **Build or run something:** the working pieces first: the interface or contract with test cases, config files, the commands, a task order, a results template, the questions to settle. An explainer page or deck is a companion, not the main piece.
- **Give feedback or answer:** questions the reader can answer from their own experience, each one whose answer would change the proposal (not the questions meant for reviewers), and a reply they can copy and fill in, with where to send it. Put the ask in the first paragraph, and what the reader gives up before how it works.
- **Decide:** what the deciders need to settle it, in the form their venue uses: the recommendation and what would change it, the conditions to agree, the cost in time or effort, and the decision record ready to fill in where decisions are kept (an issue comment, meeting minutes, an email). For a meeting, an agenda. Frame it as the venue does: an open-source call settles conditions on a proposal, it does not pick from a menu of options unless the source has one. A deck only if something is shown on screen, and then it carries what the pre-read cannot (the figure, the question to settle), not a copy of the memo.
- **Change how something is run (a policy, a process, an operating standard):** what the rule would do on day one with today's numbers, and the few decisions only the meeting can make (3-5 at most; fold the rest into proposed defaults the meeting accepts in one go), each with the rule, step or threshold it sets. Then the working rules, not only the case for them: who checks what and when (each role's part), the steps in order with the condition that starts each one, when to escalate, stop and resume and who decides, the thresholds still open set beside this case's numbers as reference, a draft of the standing rule, where it goes in the documents people already work from, and the case written up as a filled-in example of the new report or checklist. The explainer or deck is a companion.
- **Understand or learn:** the explainer, page or deck, with figures.

Then the venue, from this table. Drop anything nobody will open: a separate file that repeats what a piece already holds (alt text already in the post, a README that restates the reply), and extra variants of a figure nobody asked for.

| Reader and venue | Main piece | Companions |
|---|---|---|
| Leadership, a decision in a meeting | `decision-memo`, laid out with `page` as the pre-read | `deck` for the meeting (5-8 slides), a 3-line summary for chat, the 5 likely questions with answers |
| Maintainers or a committee, a proposal to accept | A review note: the recommendation, the conditions, the gaps found, the cost | the agenda, the decision record to post, the likely questions |
| Leadership, a status or results report | `leadership-update` with `page` | 3-line summary for chat |
| Anyone, in a chat channel (Slack, Teams) | The post and its thread replies as text to paste (`references/forms.md`) | the full page as a link or PDF, figures as PNG; chat apps do not preview HTML files |
| A team, introducing a system or a change | `page`: what it is, what changes for them, how it works, what to do first | `deck` for the team meeting, a FAQ, a glossary only if terms are new |
| A team about to build | The starter kit (`references/forms.md`): contract, configs, task order, templates, open questions | a short start-here page; a kickoff `deck` only if there is a meeting |
| The public, a repository | README (`references/forms.md`) | one figure of how it works, a quick-start that runs |
| The public, a blog or release post | The post (`references/forms.md`) | a 2-line social summary; a reply template when the post asks for feedback |
| The public, a talk or a video | A script with a screen list (`references/forms.md`) | `deck` as the screens, a title and description, thumbnail text of at most 5 words |
| An academic audience, a seminar or class talk | `deck` with speaker notes | a one-page handout with references, the likely questions |
| An academic audience, a paper or report | The section or paper in the venue's structure (`references/forms.md`) | numbered figures with captions, a reference list |

## 4. Decide the figures (Should)

Go through the key lines one by one and ask: would a picture make this point faster than a sentence or a table?

- **Yes, for:** how something works (a mechanism, a flow), before and after, who does what, when things happen, a comparison of numbers.
- **No, for:** a single number, a list, a definition, anything a sentence says as fast.

Draw each figure with `figure` (diagrams) or as a chart (numbers), with its claim as one sentence first. Usually 1-3 figures in a set; one per key line at most. The same figure is reused across pieces (the page, the slide, the README), redrawn only where the venue needs it (larger labels for a screen, light and dark for GitHub). Put each figure next to the text that makes its claim.

## 5. Make the pieces (Must)

1. **Main piece first,** with the skill named in section 3. Then the companions, derived from it.
2. **Same facts everywhere.** Numbers, dates, names and open questions match across every piece; a companion never says more than the main piece.
3. **Each piece fits its venue's limits:** a slide has one message, a summary fits a chat window, a script reads aloud in the time given (about 130 spoken words a minute), a README's code runs as written.
4. **No date, author, version or status line the source does not give.** **Gaps stay visible to the person, not to an audience.** In a pre-read for leadership or a team, mark them "To confirm". On anything shown to an audience (slides, screens, a public piece), never print a placeholder: say what is known, put the gap in the speaker notes and in your reply.
5. **Commands and code only from the source.** Every package name, install command, import, function, flag and URL a reader might copy appears in the source; where one is missing, say the step in words and list the gap in your reply. A command the source does not give is an invented fact.
6. **Measure, do not guess.** Count a script's spoken words before stating its length. Run the figure skill's `render.py` on every page and figure for its real screen; act on phone findings only for pieces opened on a phone (a link in chat, a one-pager, a public page). It reports text that overlaps, is cut off or leaves its slide, and photographs each slide; look at the PNGs too. For print, make a PDF with headless Chrome and check every page. Nothing overlaps or scrolls sideways. Render once at the end, at most twice more after fixes, then list what is still wrong in the reply.

## 6. Check before handing over (Must)

1. Run `doc-review` on the main piece as its reader would, and fix every Critical and Major finding.
2. Run `figure`'s own checks on every figure (render, measure, look) for the screens in section 5, rule 6.
3. Compare every piece with the main piece and with the source: numbers, dates, names, claims. Titles, slide titles and figure captions too: none claims more than the text under it, and each caption holds for every point in its chart. Every number built on an assumption names it in the same sentence, and every action not yet taken reads as pending.
4. Read the set as the reader, in the order they will meet it: does the first thing they see carry the point and what to do?

## 7. Deliver

Put the set in one folder (`<topic>/` unless the person names one), with the main piece first by name (`01-...`). The folder holds only what the reader gets: build scripts, drafts and intermediate files go in `_work/` beside it, or are deleted. Moving files out never removes a working piece the reader needs (a rule, a template, a checklist, a flow). In the reply:

1. The four things from section 1, one line each, marked "assumed" where you assumed.
2. The pieces, one line each: path, what it is, when to use it.
3. Open questions the material did not answer.

Do not paste the pieces into the reply unless asked; a short summary for chat may be pasted, since it is meant to be copied.
