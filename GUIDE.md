# Guide: add the decision store everywhere you use Claude

Short version: you keep one file, `DECISIONS.md`. In every place you use
Claude you do two things: give Claude the instruction block from
`INSTRUCTIONS.md`, and make the file visible to it. How you make it visible
depends on the place.

| Where you use Claude | Claude can write the file? | Where the file lives | Block goes in |
| --- | --- | --- | --- |
| Claude Code (terminal, IDE, desktop app) | yes | `~/.claude/DECISIONS.md` (all projects) and `DECISIONS.md` in a project | `~/.claude/CLAUDE.md` |
| Claude Code in the cloud (claude.ai/code, phone) | yes, inside the repo | `DECISIONS.md` in the repo | the repo's `CLAUDE.md` |
| claude.ai Project | no | uploaded to the Project knowledge | Project instructions |
| claude.ai plain chat | no | pasted or attached at the start | Settings, Instructions for Claude |
| claude.ai memory | no | not a store, only a reminder | "remember this" |

Everything below assumes you have this repo's files on hand (clone it or
download the ZIP).

---

## 1. Claude Code (terminal, IDE extensions, desktop app)

Claude Code can read and write files, so it does all the bookkeeping itself.
Set it up once for all your projects.

**Step 1: the instruction block, once.**
Open (or create) `~/.claude/CLAUDE.md`. Paste the block from
`INSTRUCTIONS.md` (everything between the two `====` lines) at the end. This
file is read at the start of every Claude Code session in every project.

**Step 2: your personal store, once.**
Copy this repo's `DECISIONS.md` to `~/.claude/DECISIONS.md`. Decisions that
hold in all your projects (your style, your safety rules) go here.

**Step 3: a store per project, when you want one.**
Copy `DECISIONS.md` into the project folder. Decisions about that project go
here. Both files are used together.

The file holds your own words. If the project is a public repo, do not commit
it: add `DECISIONS.md` to `.gitignore`. In a private repo, committing it is
fine and lets the cloud and your other machines see it.

**Step 4 (recommended): let a hook show the index at session start.**
Without it Claude reads the top of the file when the session starts, because
the block tells it to. With it the index is already in front of Claude, and it
costs a little less effort.

1. Copy `hooks/decisions.py` to `~/.claude/decisions/decisions.py`.
2. Open `~/.claude/settings.json` and add the `SessionStart` entry from
   `claude-code/settings.hook.json`. If the file already has a `hooks`
   section, add the entry to the existing `SessionStart` list instead of
   making a second one.
3. You need Python 3 installed. On Windows use `python` instead of `python3`
   in the command (not tested).

What it does: when a session starts or after `/clear` or a compaction, it
prints one line per decision (id, title, topics) from both stores. It does
nothing in a folder without a store. Claude Code allows at most 10,000
characters from a hook; with a longer index the script cuts the list and says
so (that is roughly 150 to 200 decisions; then trim the store or split it).

**Step 5: check that it works.**
Start Claude Code in a project, say "from now on, always answer in short
sentences", and look: a new entry with your exact words should appear in the
store. Then start a new session and ask "which decisions do you know about?".
`/memory` lists the CLAUDE.md files that were loaded.

**Handy commands** (optional, from `hooks/decisions.py`):
`python3 ~/.claude/decisions/decisions.py check` tests the layout of the
project store; `reindex` rebuilds its index; `find word` and `show D-007`
print entries.

**For the cloud version of Claude Code (claude.ai/code, phone)** the files in
your home folder are not there; only the repository is. So for a repo you use
there: commit `DECISIONS.md` (private repos only), paste the block into the
repo's `CLAUDE.md`, and (optionally) put `decisions.py` in `.claude/` and the
hook into `.claude/settings.json` with the command
`python3 "$CLAUDE_PROJECT_DIR/.claude/decisions.py" hook`.

**If you have only a few decisions** (say fewer than 30) you can skip the hook
and add the line `@DECISIONS.md` to a CLAUDE.md: Claude Code then loads the
whole file at the start. It costs more context the bigger the file gets.

---

## 2. claude.ai Projects

A Project cannot be written to by Claude, so you are the courier for new
entries. That is a copy and paste, nothing more.

1. Create the Project (or open it) and open its instructions.
2. Paste the block from `INSTRUCTIONS.md` into the instructions.
3. Upload your `DECISIONS.md` as a Project knowledge file. Use a store
   dedicated to this Project, or your personal one, or both.
4. Work as usual. When you state a preference, Claude answers and then ends
   with **Decision to save**: a complete entry and an index line.
5. Paste them into your `DECISIONS.md` on your computer (add the entry at the
   bottom, the index line in the index), then replace the file in the
   Project knowledge (remove the old upload, add the new one). Do it when
   you have a few, not after every message. Until you do, say the new
   decisions again at the start of a later chat, or paste the new entries into
   it, since the Project cannot see them yet.

If the file is large, Claude may only see parts of it. Keep the INDEX at the
top and the file lean (see "Keeping it healthy").

---

## 3. claude.ai plain chat (and the phone and desktop apps)

1. Open Settings, then Your Claude, then Instructions for Claude, and paste
   the full block from `INSTRUCTIONS.md`. If it does not fit, use the short
   version from the same file. This applies to all your chats (not to Claude
   Code).
2. Start a chat where decisions matter by attaching or pasting your
   `DECISIONS.md`. For a long file, paste just the INDEX and say "ask me for
   an entry when you need it".
3. When Claude ends an answer with **Decision to save**, copy the entry and the
   index line into your `DECISIONS.md`, kept somewhere you can reach from
   every device (a notes app, a cloud drive, a private repo).

In a chat nothing is saved by Claude itself. The decision only counts after
you paste it into your file.

---

## 4. claude.ai memory

Memory is something claude.ai maintains on its own, as summaries. It does not
keep your exact words and you do not control its wording, so it cannot be the
decision store. It is useful as a reminder to use the store:

1. Make sure memory is on (Settings, Your Claude).
2. In a chat, say: "Remember: my decisions live in a DECISIONS.md file. If I
   have not shown it, ask me to paste it. Never contradict a decision in it
   without asking me. When you cannot write files, end your answer with a
   'Decision to save' block I can paste into it."
3. Check or delete what it keeps under Settings, Your Claude, Manage.

Projects have their own memory, so say it once inside each Project, too.
Memory availability depends on your plan.

---

## 5. Other ways to reach Claude

- **Claude Agent SDK**: it loads CLAUDE.md files by default, so the setup of
  section 1 works there.
- **Claude API (Messages)**: nothing is loaded for you. Put the block into the
  system prompt and the store (or only its index) into the first message.
  Anthropic also offers a Memory tool for the API, in which your own code
  stores the files; the same `DECISIONS.md` can sit in that folder.

---

## Keeping it healthy

- **Read it now and then.** Open `DECISIONS.md` every month or two. Delete
  what no longer applies, fix what is unclear. Claude is told to ask you about
  old decisions that stopped looking good; it is your file, though.
- **Keep it small.** One decision per entry, a title of a few words, one or two
  sentences of summary. The index is read every session; a long one wastes
  context.
- **Few topics.** A handful of words you reuse (workflow, style, safety, ...),
  or `all` for rules that apply everywhere.
- **Not everything is a decision.** "Do it now" is not recorded; "always do it
  this way" is. If Claude records a one-off by mistake, delete the entry.
- **If Claude seems to ignore the store**, ask: "Which decisions in
  DECISIONS.md bear on this?" It should name and open them. If it cannot see
  the file, the setup for that place is missing (section 1 to 4).
- **What Claude cannot guarantee.** CLAUDE.md and instructions are context, not
  enforcement: Claude follows them well but not with certainty. For a rule that
  must never be broken, also use Claude Code's permission settings or a hook.
