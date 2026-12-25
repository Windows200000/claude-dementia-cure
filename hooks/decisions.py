#!/usr/bin/env python3
"""Helper for a DECISIONS.md decision store (Python 3.8+, standard library only).

  decisions.py hook             print the index for a Claude Code SessionStart hook
  decisions.py check [FILE]     check layout and open conflicts, exit 1 and list them; long titles are notes
  decisions.py reindex [FILE]   rewrite the INDEX block from the entries
  decisions.py find KEYWORD...  full entries matching keywords/topics first, then text hits
  decisions.py show D-007       one entry in full
  decisions.py update [FILE] [--force|--dry-run]
                                update the instruction block in ~/.claude/CLAUDE.md from the kit repo
                                (the hook does this itself at most weekly; DECISIONS_NO_UPDATE=1 turns it off)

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
LONG_TITLE = 60
REQUIRED = ["Date", "Author", "Scope", "Status", "Topics", "Keywords", "Summary"]

PREFACE = (
    "[Decision store ({where}): the owner's standing decisions, as id, title and [topics]. "
    "A title only says whether an entry may be relevant, never what to do. Once you know the "
    "area you work on, read its entries in full (`python3 {script} find KEYWORD...` or open "
    "{path}); give subagents the full entries with the owner's words, they do not see this list. "
    "Record every new durable preference, rule, answer or correction of the owner at once, "
    "with their exact words (not one-offs). A conflict with an entry, a \"maybe\" included, is "
    "never simply accepted: ask the owner with both quotes and dates.]"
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


def open_conflicts(entries):
    """A "Links: conflicts D-nnn" stays on an entry until the owner has settled it."""
    out = []
    for e in entries:
        for found in re.findall(r"conflicts\s+((?:(?:project|general)\s+)?D-\d+(?:\s*,\s*(?:(?:project|general)\s+)?D-\d+)*)", e["fields"].get("Links", ""), re.I):
            out.append(f"{e['id']}: open conflict with {found}: ask the owner with both quotes and dates, then settle both")
    return out


def notes(entries):
    """Advice only: never fails a check, so older stores stay valid."""
    return [f"{e['id']}: note: long title ({len(e['title'])} characters): a few words on where it is relevant"
            for e in entries if len(e["title"]) > LONG_TITLE]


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
        if re.match(r"(expired|outdated|overtaken|replaced|superseded)\b", f.get("Status", ""), re.I):
            out.append(f"{who}: outdated or overtaken entries are deleted, not kept")
        status, marked = f.get("Status", "").lower(), e["title"].lower().endswith("(maybe)")
        if status.startswith("maybe") and not marked or marked and not status.startswith(("maybe", "proposed")):
            out.append(f"{who}: a maybe has both 'Status: maybe' and a title ending '(maybe)'")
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
        out += [f"[OPEN CONFLICT in {path.as_posix()}: {c}]" for c in open_conflicts(parse(text))]
        out += [index_line(e) for e in parse(text)] or ["(no decisions recorded yet)"]
    used = 0
    for i, line in enumerate(out):
        used += len(line) + 1
        if used > CAP:
            out = out[:i] + ["[WARNING: the index is longer than Claude Code's 10,000-character hook limit "
                             "and was cut here. Tell the owner: split or trim the store. Search the file "
                             "with `find` for the entries that are missing from this list.]"]
            break
    note = None if os.environ.get("DECISIONS_NO_UPDATE") else update_block(Path.home() / ".claude" / "CLAUDE.md", quiet=True)
    if note:
        out.insert(0, "[Kit: " + note + ". Tell the owner in one sentence.]")
    print("\n".join(out))


# ---- keeping the instruction block current -------------------------------------------------
RAW = os.environ.get("DECISIONS_KIT_RAW", "https://raw.githubusercontent.com/Windows200000/claude-dementia-cure/main/")  # override only for tests
BLOCK_RE = re.compile(r"=+ DECISION STORE: START =+\n.*?\n=+ DECISION STORE: END =+", re.S)
VER_RE = re.compile(r"Kit version:? (\d+\.\d+\.\d+)")
CHECK_DAYS = 7
MAX_BLOCK = 30000


def vtuple(v):
    return tuple(int(x) for x in v.split("."))


def fetch(name, timeout=5):
    import urllib.request
    with urllib.request.urlopen(RAW + name, timeout=timeout) as r:
        return r.read().decode("utf-8")


def update_block(target, force=False, dry=False, quiet=False):
    """Replace the instruction block in `target` (default ~/.claude/CLAUDE.md) with the
    newest one from the kit repo. Weekly throttle unless force. Returns a message or None.
    Only the text between the START and END lines is touched; a backup is kept as <file>.bak."""
    import time
    stamp = Path.home() / ".claude" / "decisions" / "last_update_check"
    if not force and stamp.is_file() and time.time() - stamp.stat().st_mtime < CHECK_DAYS * 86400:
        return None
    if not target.is_file():
        return None
    text = target.read_text(encoding="utf-8")
    m = BLOCK_RE.search(text)
    if not m:
        return None   # this file does not carry the block: nothing to update
    try:
        remote = fetch("VERSION").strip()
        vtuple(remote)
    except Exception as e:   # offline, rate limited, bad answer: stay silent, retry next week
        return None if quiet else f"update check failed: {e}"
    try:
        stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp.write_text(remote + "\n", encoding="utf-8")
    except OSError:
        pass
    local = (VER_RE.search(m.group(0)) or [None, "0.0.0"])[1]
    if vtuple(remote) <= vtuple(local):
        return None if quiet else f"kit block is current ({local})"
    try:
        new = BLOCK_RE.search(fetch("INSTRUCTIONS.md")).group(0)
        vm = VER_RE.search(new)
        if not vm or vm.group(1) != remote or len(new) > MAX_BLOCK:
            return f"kit {remote}: the new block failed the sanity check; not applied"
        note = ""
        try:   # first changelog section = what is new
            sec = re.search(r"^## (\d+\.\d+\.\d+)\n(.*?)(?=^## |\Z)", fetch("CHANGELOG.md"), re.S | re.M)
            note = " ".join(sec.group(2).split())[:300] if sec else ""
        except Exception:
            pass
    except Exception as e:
        return None if quiet else f"update failed: {e}"
    if dry:
        return f"would update {local} -> {remote}: {note}"
    target.with_name(target.name + ".bak").write_text(text, encoding="utf-8")
    target.write_text(BLOCK_RE.sub(lambda _m: new, text, count=1), encoding="utf-8")
    return f"decision-store block updated {local} -> {remote} in {target.as_posix()} (applies from the next session): {note}"


def cmd_update(args):
    flags = [a for a in args if a.startswith("--")]
    files = [a for a in args if not a.startswith("--")]
    target = Path(files[0]) if files else Path.home() / ".claude" / "CLAUDE.md"
    msg = update_block(target, force="--force" in flags, dry="--dry-run" in flags)
    print(msg or "no update due (checked within the last week; use --force)")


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
    elif cmd == "update":
        cmd_update(args)
    elif cmd == "check":
        p = file_arg(args)
        text = p.read_text(encoding="utf-8")
        entries = parse(text)
        bad = problems(text) + open_conflicts(entries)
        for line in bad + notes(entries):
            print(f"{p}: {line}")
        if not bad:
            print(f"{p}: ok")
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
