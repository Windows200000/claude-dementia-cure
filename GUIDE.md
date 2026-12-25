# Guide: add the decision store everywhere you use Claude

Kit home: https://github.com/Windows200000/claude-dementia-cure (public repo; fix problems there, see `MAINTAINING.md`).

Short version: in every place you paste the instruction block from
`INSTRUCTIONS.md` once. Its SETUP step makes Claude inspect what that
environment offers (files, hooks, connectors with write access, memory,
past-chat search, output files), pick the most persistent hands-free way to
keep the store and reload it in new sessions, set it up, and tell you which
way it chose. You never copy, paste or upload entries: if that is ever needed,
the setup is incomplete.

**The recipes below are light suggestions, not the main path.** Claude decides
for itself. Use them to give it a head start, or to check its choice in a
difficult environment (for example claude.ai, where files do not carry between
chats). If you connect a connector with write access first, Claude will find
it and normally prefers it.

| Where you use Claude | Typical choice Claude makes | Carries into new chats by | One-time setup |
| --- | --- | --- | --- |
| Claude Code (terminal, IDE, desktop app) | `~/.claude/DECISIONS.md` and a project `DECISIONS.md`, written by Claude | the file | block in `~/.claude/CLAUDE.md` |
| Claude Code in the cloud (claude.ai/code, phone) | `DECISIONS.md` in the repo | the file (commit it, private repos only) | block in the repo's `CLAUDE.md` |
| Claude Desktop with a filesystem extension | a local `DECISIONS.md`, written by Claude | the file | block in Settings + the extension |
| claude.ai (web, desktop, phone) with a write connector | `DECISIONS.md` in Drive, GitHub or Notion, written by Claude | the connector | block + connect once |
| claude.ai without a write connector | output file `DECISIONS.md` each time it changes, plus memory lines | memory, and past-chat search | block + memory on |

Everything below assumes you have this repo's files on hand (clone it or
download the ZIP).

## Updates

The block carries the kit version. About once a week Claude checks `VERSION` in
this repo and, if it is newer, replaces its copy of the block and tells you in a
sentence what changed (it refuses and asks if the new text wants anything beyond
keeping the store). With the optional hook (Claude Code, Step 4 below) the script
does the same check itself, at most once a week, and updates the block in
`~/.claude/CLAUDE.md`; turn that off with the environment variable
`DECISIONS_NO_UPDATE=1`. To update right now: ask Claude, or run
`python3 ~/.claude/decisions/decisions.py update --force`.

---

## 1. Claude Code (terminal, IDE extensions, desktop app)

Claude Code can read and write files, so it does all the bookkeeping itself.
Set it up once for all your projects.

**Step 1: the instruction block, once.**
Open (or create) `~/.claude/CLAUDE.md`. Paste the block from
`INSTRUCTIONS.md` (everything between the two `====` lines) at the end. This
file is read at the start of every Claude Code session in every project.

**Step 2: your personal store, once.**
Copy this repo's `DECISIONS.md` to `~/.claude/DECISIONS.md`. Only decisions that
hold in ALL your projects (your style, your safety rules) go here. This file is
loaded in every session, so keep it short; anything about one project belongs in
that project's own store (step 3).

**Step 3: a store per project, when you want one.**
Copy `DECISIONS.md` into the project folder. Decisions about that project go
here, not in the personal store. Claude puts each new decision in the right one
for you. Both files are used together.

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

**Instead of the long block: the MCP server.** Claude sets this up by itself only
when no store exists yet; with an existing store only when you ask ("set up the
decision store's MCP server"). An update of the block never installs it.

1. `decisions.py`, `decisions_mcp.py` and `INSTRUCTIONS.md` go into
   `~/.claude/decisions/`.
2. `claude mcp add --scope user decisions -- python3 /full/path/to/.claude/decisions/decisions_mcp.py`
3. The block in `~/.claude/CLAUDE.md` shrinks to the START line, the END line and
   between them "Kit version: <version>, served by the decision-store MCP server:
   ..." (wording in the block's SETUP). The script goes by these words.
4. Keep the hook of step 4: it prints the index only when it is too long for the
   server instructions (4,096 characters in current Claude Code, 2,048 in
   versions before 2.1.296, where a longer list is cut and Claude is told to ask
   for it), and it refreshes the server's `INSTRUCTIONS.md` weekly (text only).
5. Claude Code may ask once whether the tool `decision_store` may be used.

The server runs on your machine only (stdio) and reads and writes nothing but
the two store files. To remove it: `claude mcp remove decisions` and paste the
block again.

**Step 5: check that it works.**
Start Claude Code in a project, say "from now on, always answer in short
sentences", and look: a new entry with your exact words should appear in the
store. Then start a new session and ask "which decisions do you know about?".
`/memory` lists the CLAUDE.md files that were loaded.

**Handy commands** (optional, from `hooks/decisions.py`):
`python3 ~/.claude/decisions/decisions.py check` tests the layout of the
project store (layout, open conflicts, long titles); `reindex` rebuilds its index; `find word` and `show D-007`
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

## 2. claude.ai (web, desktop app, phone): chats and Projects

What claude.ai offers, from Anthropic's help pages (see "What the research
found" below): Claude can create files in a sandbox, it keeps its own memory
(on by default), it can search your past chats (paid plans), and connectors
let it read and sometimes write Drive, GitHub, Notion and other services. It
is **not** documented that Claude can edit a Project's knowledge files, or that
a file it created in one chat can be opened in another. So the store is carried
by a connector or by memory, not by Project knowledge.

**One-time setup, same in plain chats and Projects:**

1. Paste the block from `INSTRUCTIONS.md`: for all chats in Settings, Your
   Claude (Instructions for Claude / personal preferences); for one Project in
   its instructions. If the full block does not fit, use the short version.
2. Settings, Your Claude: turn memory on, and "Search and reference chats" on
   if your plan has it.
3. Best option, connect a connector with write access once (Settings,
   Connectors): Google Drive, GitHub, Notion, or your own remote MCP server.
   Check on its directory page that it lists write actions. The store then
   sits in a `DECISIONS.md` document there, Claude reads it at the start of a
   chat and writes it when a decision changes. Allow its write tool without
   asking each time, if your plan lets you (otherwise you get one approval
   click per write, which is the only interaction left).
4. Check: tell Claude "from now on, always answer in short sentences", then
   open a brand-new chat and ask "which decisions do you know about?".

**What happens in a chat:**

- At the start of its thinking on every turn, Claude restates the index and
  the relevant entries, so the store cannot fall out of context.
- With a connector: it writes the store there.
- Without one: whenever a decision changes it outputs the complete updated
  `DECISIONS.md` as a file (you can ignore it) and saves a one-line entry with
  your exact words to its memory. In a new chat it reads memory and searches
  your past chats for the latest "DECISION STORE" file, and rebuilds the
  store.

**Honest limits.**

- Memory is managed by claude.ai. Anthropic does not say it keeps wording
  letter for letter, and Claude may not always save a line when asked. Test
  once (step 4). A connector is the reliable route for exact words.
- Past-chat search is retrieval, not a guarantee, and exists on paid plans
  only. Incognito chats are left out of it, and so is a chat started with
  memory off.
- Memory in a Project is separate from memory outside it: decisions made in a
  Project stay in that Project's memory. For decisions that hold everywhere,
  use the connector store (one store for all chats and Projects).
- **Without a write connector, memory off, and no past-chat search** (for
  example the free plan with memory switched off, or incognito chats), claude.ai
  cannot carry decisions into a new chat without you. The closest option: it
  still restates the store every turn and outputs the file within the chat, and
  you can attach that file to later chats. Connect a connector to avoid this.

---

## 3. Claude Desktop with a filesystem extension

The kit's own server (section 1) works here too: add it to Claude Desktop's MCP
settings with the command `python3 /full/path/decisions_mcp.py` and, for a
project store, the environment variable `DECISIONS_PROJECT_DIR`. Without a hook
nothing refreshes its `INSTRUCTIONS.md`; ask Claude to run
`decisions.py update` now and then. (Not tested in Claude Desktop.)

Claude Desktop can run local MCP servers and extensions (Settings,
Extensions; the official Filesystem server lets Claude read and write the
folders you allow). Install it once, allow one folder, put `DECISIONS.md` in
it, and paste the block into Settings, Your Claude. Claude then writes the
file itself, in chats on this computer. The phone app cannot use that folder;
use a connector (section 2) for the phone, or a store that all your devices
can reach.

---

## 4. Other ways to reach Claude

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
- **Keep it small.** One decision per entry, a title of a few words on where it is relevant, one or two
  sentences of summary. The index is read every session; a long one wastes
  context.
- **Few topics.** A handful of words you reuse (workflow, style, safety, ...),
  or `all` for rules that apply everywhere.
- **Not everything is a decision.** "Do it now" is not recorded; "always do it
  this way" is. If Claude records a one-off by mistake, delete the entry.
- **If Claude seems to ignore the store**, ask: "Which decisions in
  DECISIONS.md bear on this?" It should name and open them. If it cannot see
  the file, the setup for that place is missing (sections 1 to 3).
- **What Claude cannot guarantee.** CLAUDE.md and instructions are context, not
  enforcement: Claude follows them well but not with certainty. For a rule that
  must never be broken, also use Claude Code's permission settings or a hook.

---

## What the research found (checked 10.12.2026)

- Memory: [Anthropic help, chat search and memory](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context):
  Claude saves memory as individual topics while you chat, on its own or when
  you say "remember this"; it can be told to change or forget items; each
  Project has its own memory. It does not say wording is kept exactly.
- Past chats: same page: Claude can search earlier chats (paid plans, web,
  desktop, mobile); the search shows as a tool call; incognito is excluded.
- Files: [create and edit files](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude):
  Claude gets a sandbox and can create files, which you download or save to
  Drive "throughout your conversation". Nothing says they are readable in a
  later chat. Project files are readable by that sandbox; nothing says Claude
  can edit knowledge files.
- Connectors: [connectors help](https://support.claude.com/en/articles/11176164-use-connectors-to-extend-claude-s-capabilities):
  available on web, desktop and mobile; Drive write access is implied; each
  connector's directory page lists its read and write actions. Custom remote
  MCP connectors work on all plans (Free: one). Third-party reports say the
  GitHub connector can write; one reports 403 failures. Treat that as
  unverified.
- Local files: [desktop extensions](https://www.anthropic.com/engineering/desktop-extensions)
  and the MCP Filesystem server give Claude Desktop write access to chosen
  folders.
- Unverified by me: whether instructions can force memory to hold exact
  words, and whether the "new Projects" beta (which collects "the files you
  add and the files Claude produces") makes created files readable later.
