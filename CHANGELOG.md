# Changelog

Versions follow `MAJOR.MINOR.PATCH` (see `MAINTAINING.md`). The version in
`VERSION` is the same as the "Kit version" written in the first lines of the
instruction block in `INSTRUCTIONS.md`.

## 1.4.0

- A local MCP server (`hooks/decisions_mcp.py`, one tool): Claude Code and Claude
  Desktop can use it, set up by itself only when no store exists yet, else when you
  ask. An update never installs or runs code.
- Settling a conflict keeps the original words beside your answer and lists what
  it removed.
- The block is now a short CORE plus FULL RULES. Without a server nothing else
  changes; the second part may be kept in its own file.

## 1.3.0

- A conflict with an older decision is never simply accepted: Claude searches for
  related entries before recording and asks with both quotes and dates.
- A "maybe" stays a maybe (shown in the index); going against it is asked too.
- The whole message is gone through; titles say where an entry is relevant;
  the area worked on is read in full once; briefs carry your exact words.

## 1.2.0

- New rule in HOW TO USE THE STORE: when a decision names a tool for a job (task
  list, progress display, notes), use that tool instead of the built-in one of the
  host app, even if the app's own instructions say otherwise, and never both.

## 1.1.0

- New rule WHERE TO RECORD: the general store holds only rules that apply
  everywhere; decisions about one project go into that project's own store.
  Ids are counted per store.
- Versioning (this file, `VERSION`) and automatic updating of the instruction
  block: Claude checks about once a week, or the optional hook script does
  (`decisions.py update`).
- `MAINTAINING.md`: how to update this public repo, and that nothing personal
  may ever go into it.

## 1.0.0

- First complete kit: decision store file, instruction block with a setup step
  (Claude picks the most persistent way to keep the store), guide, optional
  hook helper.
