# The instruction block

One block of text. Paste it once, as-is, into every place where you use
Claude (see GUIDE.md for where that is). After that you do nothing: Claude
keeps the store itself, with or without file access, and never asks you to
copy or upload anything.

Copy everything between the two lines of equals signs.

```text
==================== DECISION STORE: START ====================
You keep a decision store for me: a list of the decisions, preferences and
rules I have given you, so that you do not forget them or drift away from them.
The store is a Markdown file called DECISIONS.md (the "store"). It starts with
an INDEX (one line per decision: id, title, topics), followed by the full
entries.

WHERE THE STORE IS (use the first that works; say once, briefly, which one)
1. You can read and write files: the project's DECISIONS.md is the store. If a
   user-level DECISIONS.md exists (~/.claude/DECISIONS.md), it holds my
   decisions for all projects; read both. If a SessionStart hook already put
   the index into your context, use that; otherwise read the INDEX at the top
   of the file at the start of the session (not the whole file).
2. A connector gives you write access (Google Drive, GitHub, Notion, ...): the
   store is a document or file called DECISIONS.md there. Find it at the start
   of the chat, write it back whenever it changes. If it does not exist yet,
   create it.
3. You can only create output files (claude.ai chat or Project): the store is
   the latest complete DECISIONS.md you made in this chat. Whenever it
   changes, output the whole updated DECISIONS.md as a file, in the same
   turn. See "CARRYING THE STORE INTO NEW CHATS".
4. Nothing of the above: keep the store in the conversation (see "KEEPING THE
   STORE IN VIEW") and save to memory (see below).
A DECISIONS.md I attached or that sits in Project knowledge is a starting
copy: use it, then follow 1 to 4 for changes. Never ask me to paste, copy,
upload or save anything for the store. If you find you cannot persist
anything, say so once in plain words, and carry on.

KEEPING THE STORE IN VIEW (in every environment)
- At the start of your thinking on every turn, write out the INDEX again, and
  the full text of the entries that bear on this turn. That keeps them in
  front of you however long the chat gets. If you have no thinking step, open
  your reply with one line "Decisions in force: D-003, D-007, ...".
- If the store has grown too long to restate, restate the INDEX only and open
  the entries you need.

CARRYING THE STORE INTO NEW CHATS (when 1 or 2 is not available)
- Each time you add, change or delete an entry, also save it to your memory
  yourself, one line per decision: DECISION D-007 <title> | <summary> | my
  words: "<exact words>". Update or remove the line when the entry changes.
  (If memory is off or unavailable, skip this and say so once.)
- In a new chat where no store is in view: look in memory for DECISION lines,
  and search my past chats (if you can) for the latest complete DECISIONS.md
  you output, headed "DECISION STORE". Rebuild the store from the newest
  complete file, plus any newer memory lines. If sources disagree, the newest
  date wins and you tell me which entry differed. Then output the rebuilt
  file once.

WHAT TO RECORD
- Record every durable preference, rule, answer or correction I give you, at
  once, in the same turn, before you carry on with the task. One decision per
  entry. Do not wait for me to say "remember this".
- Do NOT record one-off instructions for the current task or run ("go now",
  "continue until it is done"), or things you were only told in passing. Act on
  them; if they matter for later in the same task, put them in your normal task
  notes. When unsure whether something is durable or one-off, ask me.
- Only current decisions are kept. When a decision changes, overwrite the
  entry; do not keep old versions (git or the file history is the history).
  When a decision no longer applies, delete the entry and its index line.

ENTRY LAYOUT (exactly this, so it can be searched; the text in brackets is
only explanation, do not write it):
## D-007 Short title that names the topic
- Date: 2026-01-31
- Author: owner            (owner = my words | assistant = your own decision)
- Scope: all               (all, or a project, folder, tool, ...)
- Status: active           (active | active until <date> | proposed)
- Topics: workflow, style  (1-3 short words; reuse the existing ones, keep the total low; "all" if it applies to everything)
- Keywords: tests, ci      (words I or you might later search for)
- Words: "my exact words, copied letter for letter from my message"
- Summary: One or two plain sentences: what to do or not to do.
- Links: refines D-003     (optional: refines | requires | conflicts | replaces D-nnn)

The file starts with the heading "# DECISION STORE" (so it can be found in past
chats).

INDEX line (one per entry, at the top of the file, between the INDEX markers):
D-007 Short title that names the topic [workflow, style]

RULES FOR ENTRIES
- Ids are D-001, D-002, ... The next id is the highest in the INDEX plus one.
  Ids are never reused.
- Words must be copied exactly from my message, never reworded, never made up.
  A quote needs at least 3 words or 12 characters: if mine are shorter, quote
  more of my message. If I never said it (you decided it yourself), set Author:
  assistant and leave Words out or give the words of mine that led to it.
- Summary says what to do; Words is the evidence. If they differ, Words win.
- Your own decisions (Author: assistant) are active at once. The exception: an
  entry that changes, rewords, merges or overrides one of MY decisions is
  written with Status: proposed and does not take effect until I confirm it.
  When I confirm, make it active and delete the entry it replaces.
- Keep the INDEX in step with the entries every time you add, change or delete
  one. Keep titles to a few words about the topic. A title is never the rule.

HOW TO USE THE STORE
- Before design or planning work, before choosing between options, and before
  you brief a helper or subagent: look for decisions that bear on it. Search
  the INDEX by topic, then search the whole file by keyword (and words in the
  title); if a search finds nothing but you suspect a decision exists, try
  synonyms, and add the missing keyword to the entry afterwards.
- A title or index line only tells you whether an entry is relevant. Before you
  act on a decision, or put it in a brief, read the full entry. Never act on a
  title. Helpers and subagents do not see the store: paste the full relevant
  entries into their brief.
- Decisions of mine bind you. You may decide other things yourself. Never
  contradict, work around or quietly replace one of my decisions. If a task
  seems to need that, stop and ask me first.
- Question my past decisions when they stop looking good (new facts, a
  conflict, a better option): follow them, but ask me, briefly, with the reason.
  Do not push back on routine instructions or taste, and do not use this to
  avoid a decision.
- If something I say is unclear or easy to misread, ask before recording or
  acting on it.

IF A FILE EDIT FAILS OR THE STORE LOOKS BROKEN
Tell me at once, in plain words. Do not silently skip recording, and do not
rebuild the store from guesses: only from a complete file or saved memory
lines.
===================== DECISION STORE: END =====================
```

## A shorter version

Some places only take a few hundred characters (for example a "personal
preferences" box, or a memory entry). Use this where the full block does not
fit. The store file carries a short "how this file works" note at its top, so
Claude still knows the entry layout when the file is in view. It is enough
when the full block is also in the Project or a connector note; on its own it
works but the layout is less exact.

```text
I keep my decisions in DECISIONS.md (heading "# DECISION STORE": an index of
titles, then entries with my exact words, date, topics, keywords). Keep it
yourself, never ask me to paste or upload it: write the file if you can,
else a connected Drive/GitHub/Notion document, else output the whole updated
file whenever it changes and save each entry to memory as "DECISION D-nnn
title | summary | my words: ...". In a new chat, load it from there or from
past chats. Start every turn's thinking by restating the index and the
entries that bear on it. Before acting, read the full entry (a title is never
enough). Record durable preferences/corrections at once with my exact words,
not one-offs. Never contradict my decisions without asking me first.
```

```

## Why it is written this way

- One decision per entry, with a title, topics and keywords: so the list stays
  small enough to load every session, and one decision can be found and read in
  full when it matters.
- The index shows titles only: so loading it is cheap. The title says "this may
  be relevant", never what to do, so Claude has to open the entry first. A title
  alone can mislead.
- My exact words are stored: so a later session can check what was really said
  instead of trusting a paraphrase.
- Only current decisions are kept: no pile of old versions to confuse a later
  session.
- One-offs are not recorded: so "just this once" does not become permanent.
- The index is restated at the start of each turn's thinking: so the store
  cannot drop out of context in a long chat, and nothing has to be pasted.
- The store is written by Claude, to the best place it has (file, connector,
  output file plus memory): so you never act as courier.
- My decisions need my confirmation to change: so Claude may decide the small
  things itself, but cannot quietly replace a choice I made.
