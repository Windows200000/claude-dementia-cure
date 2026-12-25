# Maintaining this repo

**Home:** https://github.com/Windows200000/claude-dementia-cure
**This repo is PUBLIC.** Anyone can read every file and every commit.

## Rule 1: nothing personal, ever

Never commit anything that identifies a person, a machine or a private project:

- names, e-mail addresses, usernames, account or machine names, IP addresses,
  host names or domains, file paths that contain a user name
- the content of anyone's real decision store (the files here are an empty store and
  a made-up example), memory files, chat excerpts, tokens, keys, passwords
- names of private projects, repos or tools, or details taken from them

When a change was triggered by a real situation, describe it in general words
("a project-specific decision ended up in the general store"), not with the
real entry. Use invented examples. Before every commit, read the diff
(`git diff --staged`) and search it for the things above. Commit authorship
should be the neutral AI identity already used in the history, not a personal address.

## Rule 2: this repo is the source of truth

The instruction block in `INSTRUCTIONS.md` is copied into places such as
`~/.claude/CLAUDE.md`. If the block, the guide, the template or the hook is wrong
or can be improved, change it **here first**, then refresh the copies (below).
Do not fix a copy and leave the repo stale.

## How to update the repo

1. Get a clean checkout: `git clone https://github.com/Windows200000/claude-dementia-cure` in an empty folder (not inside any project).
2. Edit the files. Keep the wording plain and keep the block in `INSTRUCTIONS.md` the one
   full copy of the text (the short version and README only point at it).
3. Where a change touches a file, check its neighbours: `INSTRUCTIONS.md` (block), `GUIDE.md`,
   `README.md`, `DECISIONS.md` (template header), `examples/DECISIONS.example.md`, `hooks/decisions.py`.
4. Line endings: the files use LF. If you are on Windows, turn `core.autocrlf` off for this
   clone, otherwise edits can fail to match.
5. Test after changing the hook, the server or the block: `python3 -m unittest discover tests` and
   `python3 hooks/decisions.py check examples/DECISIONS.example.md`. The server reads its core and
   full rules from `INSTRUCTIONS.md` (keep the `===== ... =====` marker lines); never copy that text into code.
6. Read `git diff` against Rule 1, commit with a short message that says what and why, and push
   to `main`.
7. Release: bump `VERSION` (patch = wording fix, minor = new or changed rule, major = layout
   change that breaks old stores), put the same number in "Kit version" at the top of the block,
   add a `CHANGELOG.md` entry, then tag it: `git tag vX.Y.Z` and `git push --tags`.
8. Copies refresh themselves: Claude (about weekly) and the hook script (`decisions.py update`)
   compare `VERSION` with the version in their copy of the block and replace it. Pushing to `main`
   therefore reaches every installed copy: review the diff as if you were editing their instructions
   directly, and never push half-finished text. To refresh a copy right now, run
   `decisions.py update --force` or paste the block over the old one (also update the header note in the local store).

## What lives where (so you know where to fix things)

| Problem | File |
| --- | --- |
| Claude behaves wrongly or a rule is missing | the block in `INSTRUCTIONS.md` |
| Setup steps unclear for one environment | `GUIDE.md` |
| Store layout or header text | `DECISIONS.md` (template) and the layout in the block |
| Index/search/check helper | `hooks/decisions.py` |
| MCP server (record, settle, lookup) | `hooks/decisions_mcp.py` (parsing stays in `decisions.py`) |
| This process | `MAINTAINING.md` |
