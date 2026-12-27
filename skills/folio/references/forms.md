# Forms Brief does not cover

Brief lays out pages, decks and leadership genres. These are the other forms a set may need. Wording still follows Brief's `style`, and the reader rules in Brief's `readers.md` still hold.

## README for a public repository

1. **First lines:** what it is in one sentence, who it is for, and the problem it solves; then the smallest command or example that shows it working.
2. **Install and quick start** that run as written, today. What works only later is written as a plan with its condition.
3. **How it works** in a short paragraph and, when it helps, one figure (light and dark for GitHub).
4. **Usage:** the common options with one example each; code lines of about 80 characters.
5. **Limits** stated plainly: what it does not do, what is untested.
6. **Status, license, how to contribute**, only as far as the source says.
7. Leave out internal history, customer names, people's names and internal numbers unless the source says they are public.

## Blog or release post

1. **Title and first paragraph** say what changed and why the reader should care; for a release, what they must do before upgrading comes first if anything breaks. A post asking for feedback says so in the first paragraph, with what kind of answer helps and where to send it.
2. **What it means for the reader before how it works:** who it is for, what they gain, and what they give up in their own terms (data they could lose, memory or money it costs, limits on scale, new things to operate). Then how it is decided, if it is a proposal.
   **How it works** comes after, in one short section with at most one figure: only the mechanism that changes what the reader sees (latency, consistency, failure), each statement checked against the source's exceptions. Design detail for implementers stays in the source document, linked.
3. **One concrete example or result early,** with how it was measured (machine, data, runs) when it is a number.
4. **What to do:** install, upgrade or try, step by step, in the order the reader acts. Code uses only names the source gives (package, import, function, attributes); where one is missing, say the step in words and list the gap in your reply. Keep the release date and what to install before it.
5. **Known issues and limits,** with where they are tracked.
6. **Thanks** only as the source allows; never name or describe someone who asked not to be named.
7. Alt text goes on each figure in the post. A two-line social summary goes with it. When the post asks for feedback: 4-6 questions the reader can answer from their own use, each one whose answer would change the proposal ("would losing up to a second of acknowledged writes rule this out for you?", "what speed-up would make you switch?"), not questions only the designers can answer; and a reply they can copy, fill in and post, in the post itself.

## Video or recorded talk script

1. **Two columns or alternating blocks:** what is said, and which screen is shown. One screen per idea.
2. **The first 20 seconds** say what the viewer will get and why it matters.
3. **Spoken sentences:** short, one idea each, numbers rounded as people say them ("about seventeen times faster"), the exact number on screen.
4. **Length:** about 130 words a minute; state the target length and the estimate.
5. **Screens** come from `deck` or `figure`: few words, large labels (20 px or more at 1920 wide).
6. **Title, description and thumbnail text** (at most 5 words) are part of the set; they make the same claim as the script, no bigger.

## Paper section or academic report

1. Follow the venue's template and section names; inside each section, the point comes first.
2. **Contribution** stated in the introduction as a short list of what is new.
3. **Method** detailed enough to reproduce; data, setup and measures named.
4. **Results** with their uncertainty and sample sizes; no claim beyond the data.
5. **Limitations and threats to validity** in their own section.
6. **Figures and tables** numbered, captioned so they read on their own, and referred to in the text.
7. **References** for every prior result used; never invent a citation. If the source names no reference where one is needed, list it as an open question.

## Starter kit for people about to build

1. **Start here:** the goal, what done looks like, the reading order, and who does what.
2. **The contract:** each interface between the parts they build, with inputs, outputs, errors and test cases taken from the source.
3. **Configs and commands** they can run, taken from the source. Where the source gives none, say the step in words and list the gap; a config value you propose is marked "assumed".
4. **Task order** per person, with what blocks what.
5. **The results template** for what they must report.
6. **Questions to settle,** each with a working assumption so work can start.
7. Gaps the source leaves are listed, not filled.

## Handout

One page to keep after a talk: the claim, the 3-5 key points with their evidence, one figure, the references or links, and the speaker's contact only if given.

## Post and thread for a chat channel

When the venue is Slack, Teams or a similar channel, the reader sees text in the channel, not files: an HTML file shows as a download with no preview. Write the pieces as messages to paste:

1. **The post:** what the reader should do or know, the one fact behind it, and the deadline if the source has one, in the first two lines; at most one screen in all.
2. **Thread replies,** one per topic the reader may want next (the evidence, the steps, the open questions), each a screen at most, each opening with its point.
3. **Attachments only to open if needed:** the full page as a link or PDF, a figure as PNG with its claim as the message text.

The post always carries the conclusion and the ask, even when a reply or the attachment repeats them; that is the one repetition the channel needs. Below the post, each topic lives in one place: a thread reply gives its point and points to the section of the attachment for the rest, without copying it. Three replies usually cover it; five is the most.

Use the channel's own markup (bold, lists, links), no tables wider than a chat column.

## Summary for chat

Three lines at most: the point, the one number or fact behind it, and what the reader should do (or "no action needed"), with the link to the main piece.
