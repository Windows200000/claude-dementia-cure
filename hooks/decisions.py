#!/usr/bin/env python3
"""Helper for a DECISIONS.md decision store (Python 3.8+, standard library only).

  decisions.py hook             print the index for a Claude Code SessionStart hook
  decisions.py check [FILE]     check the layout; exit 1 and list the problems if broken
  decisions.py reindex [FILE]   rewrite the INDEX block from the entries
  decisions.py find KEYWORD...  full entries matching keywords/topics first, then text hits
  decisions.py show D-007       one entry in full

The store is DECISIONS.md in the project directory ($CLAUDE_PROJECT_DIR, else the
current directory) and, for decisions that hold in every project, ~/.claude/DECISIONS.md.
Kit home (public repo): https://github.com/Windows200000/claude-dementia-cure
Nothing here is required: Claude can read and edit the file by itself. The script only
saves context (the hook) and catches slips (check, reindex).
"""
import os
import re
import sys
from pathlib import Path

NAME = "DECISIONS.md"
INDEX_RE = re.compile(r"(<!-- INDEX:START[^>]*-->\n)(.*?)(<!-- INDEX:END -->)", re.S)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
HEAD_RE = re.compile(r"^## (D-\d+) (.+?)\s*$")
FIELD_RE = re.compile(r"^- ([A-Za-z]+): ?(.*)$")
CAP = 9000   # Claude Code cuts hook output at 10,000 characters
REQUIRED = ["Date", "Author", "Scope", "Status", "Topics", "Keywords", "Summary"]

PREFACE = (
    "[Decision store ({where}): the owner's standing decisions, as id, title and [topics]. "
    "A title only says whether an entry may be relevant, never what to do. Before design or "
    "planning work, before choosing between options and before briefing a subagent, look for "
    "entries that bear on it (`python3 {script} find KEYWORD...` or open {path}) and read each "
    "in full before acting; give subagents the full entries, they do not see this list. "
    "Record every new durable preference, rule, answer or correction of the owner at once, "
    "with their exact words (not one-offs). Never contradict an owner decision without asking.]"
)


def stores():
    """The store files that exist: (label, path), project first."""
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()) / NAME
    user = Path.home() / ".claude" / NAME
    found = [("project", project)] if project.is_file() else []
    if user.is_file() and user.resolve() != project.resolve():
        found.append(("all projects", user))
    return found


def parse(text):
    """The entries of a store: [{'id', 'title', 'fields', 'text'}], comments left out."""
    body = COMMENT_RE.sub("", text)
    entries, cur = [], None
    for line in body.splitlines():
        m = HEAD_RE.match(line)
        if m:
            cur = {"id": m.group(1), "title": m.group(2), "fields": {}, "lines": [line]}
            entries.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
            f = FIELD_RE.match(line)
            if f:
                cur["fields"][f.group(1)] = f.group(2).strip()
    for e in entries:
        e["text"] = "\n".join(e.pop("lines")).strip()
    return entries


def index_line(e):
    topics = e["fields"].get("Topics", "")
    return f"{e['id']} {e['title']}" + (f" [{topics}]" if topics else "")


def current_index(text):
    m = INDEX_RE.search(text)
    return [ln for ln in m.group(2).splitlines() if ln.strip()] if m else None


def problems(text):
    out, entries = [], parse(text)
    idx = current_index(text)
    if idx is None:
        out.append("INDEX:START / INDEX:END markers not found")
    ids = [e["id"] for e in entries]
    out += [f"{i}: id used twice" for i in sorted(set(ids)) if ids.count(i) > 1]
    for e in entries:
        f, who = e["fields"], e["id"]
        out += [f"{who}: line '- {k}:' missing or empty" for k in REQUIRED if not f.get(k)]
        if f.get("Author") not in (None, "", "owner", "assistant"):
            out.append(f"{who}: Author must be owner or assistant, not '{f['Author']}'")
        if f.get("Date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["Date"]):
            out.append(f"{who}: Date must look like 2026-01-31")
        words = f.get("Words", "").strip('"“” ')
        if f.get("Author") == "owner" and not words:
            out.append(f"{who}: an owner entry needs the exact Words")
        if words and f.get("Author") == "owner" and len(words) < 12 and len(words.split()) < 3:
            out.append(f"{who}: Words too short (need 3 words or 12 characters): quote more")
        if re.match(r"expired", f.get("Status", ""), re.I):
            out.append(f"{who}: expired entries are deleted, not kept")
    if idx is not None and idx != [index_line(e) for e in entries]:
        out.append("INDEX is out of step with the entries (run: decisions.py reindex)")
    return out


def reindex(path):
    text = path.read_text(encoding="utf-8")
    if not INDEX_RE.search(text):
        sys.exit(f"{path}: INDEX:START / INDEX:END markers not found")
    lines = "".join(index_line(e) + "\n" for e in parse(text))
    path.write_text(INDEX_RE.sub(lambda m: m.group(1) + lines + m.group(3), text, count=1),
                    encoding="utf-8")
    print(f"{path}: index rewritten")


def cmd_hook():
    """SessionStart hook: plain stdout becomes context. Nothing printed without a store.
    Claude Code caps hook output at 10,000 characters: past CAP the index is cut and says so."""
    script = Path(__file__).as_posix()
    out = []
    for label, path in stores():
        text = path.read_text(encoding="utf-8")
        bad = problems(text)
        out.append(PREFACE.format(where=label, script=script, path=path.as_posix()))
        if bad:   # fail fast: the owner and Claude both see the damage
            out.append(f"[WARNING: {path.as_posix()} has problems; tell the owner: " + "; ".join(bad) + "]")
        out += [index_line(e) for e in parse(text)] or ["(no decisions recorded yet)"]
    used = 0
    for i, line in enumerate(out):
        used += len(line) + 1
        if used > CAP:
            out = out[:i] + ["[WARNING: the index is longer than Claude Code's 10,000-character hook limit "
                             "and was cut here. Tell the owner: split or trim the store. Search the file "
                             "with `find` for the entries that are missing from this list.]"]
            break
    print("\n".join(out))


def cmd_find(words):
    words = [w.lower() for w in words]
    for label, path in stores():
        entries = parse(path.read_text(encoding="utf-8"))
        def key_hit(e):
            hay = (e["fields"].get("Keywords", "") + "," + e["fields"].get("Topics", "")).lower()
            return any(w in hay for w in words)
        def text_hit(e):
            return any(w in e["text"].lower() for w in words)
        shown = [e for e in entries if key_hit(e)] + [e for e in entries if text_hit(e) and not key_hit(e)]
        for e in shown:
            print(f"<!-- {label}: {path.as_posix()} -->\n{e['text']}\n")
    # no hit is a normal answer, not an error


def cmd_show(did):
    for label, path in stores():
        for e in parse(path.read_text(encoding="utf-8")):
            if e["id"].lower() == did.lower():
                print(f"<!-- {label}: {path.as_posix()} -->\n{e['text']}")
                return
    sys.exit(f"{did}: not found")


def file_arg(args):
    p = Path(args[0]) if args else Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()) / NAME
    if not p.is_file():
        sys.exit(f"{p}: no such file")
    return p


def main(argv):
    cmd, args = (argv[1] if len(argv) > 1 else ""), argv[2:]
    if cmd == "hook":
        cmd_hook()
    elif cmd == "check":
        p = file_arg(args)
        bad = problems(p.read_text(encoding="utf-8"))
        print("\n".join(f"{p}: {b}" for b in bad) or f"{p}: ok")
        return 1 if bad else 0
    elif cmd == "reindex":
        reindex(file_arg(args))
    elif cmd == "find" and args:
        cmd_find(args)
    elif cmd == "show" and args:
        cmd_show(args[0])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
