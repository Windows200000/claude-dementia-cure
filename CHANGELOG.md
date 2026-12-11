# Changelog

Versions follow `MAJOR.MINOR.PATCH` (see `MAINTAINING.md`). The version in
`VERSION` is the same as the "Kit version" written in the first lines of the
instruction block in `INSTRUCTIONS.md`.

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
