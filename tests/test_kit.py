"""Run with: python3 -m unittest discover tests. Made-up entries only; temporary folders only."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
BLOCK = re.search(r"=+ DECISION STORE: START =+\n.*?\n=+ DECISION STORE: END =+",
                  (KIT / "INSTRUCTIONS.md").read_text(encoding="utf-8"), re.S).group(0)
SHORT = ("==================== DECISION STORE: START ====================\n"
         "Kit version: 0.9.0, served by the decision-store MCP server: follow its instructions.\n"
         "===================== DECISION STORE: END =====================")


def part(name):
    return BLOCK.split(f"===== {name}: START =====\n")[1].split(f"\n===== {name}: END =====")[0]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        (self.tmp / "home" / ".claude").mkdir(parents=True)
        (self.tmp / "project").mkdir()
        self.store = self.tmp / "project" / "DECISIONS.md"
        shutil.copy(KIT / "examples" / "DECISIONS.example.md", self.store)
        self.env = dict(os.environ, HOME=str(self.tmp / "home"), USERPROFILE=str(self.tmp / "home"),
                        CLAUDE_PROJECT_DIR=str(self.tmp / "project"), DECISIONS_NO_UPDATE="1")
        self.env.pop("DECISIONS_PROJECT_DIR", None)

    def script(self, *args, path=KIT / "hooks" / "decisions.py"):
        return subprocess.run([sys.executable, str(path), *args], env=self.env, capture_output=True, text=True)

    def rpc(self, *calls):
        msgs = [{"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"}]
        msgs += [{"jsonrpc": "2.0", "id": i, "method": m, "params": p} for i, (m, p) in enumerate(calls, 1)]
        out = subprocess.run([sys.executable, str(KIT / "hooks" / "decisions_mcp.py")], env=self.env, text=True,
                             input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True, check=True)
        return [json.loads(x)["result"] for x in out.stdout.splitlines()]

    def tool(self, **args):
        r = self.rpc(("tools/call", {"name": "decision_store", "arguments": args}))[1]
        return r["content"][0]["text"], r["isError"]


class Server(Base):
    def test_same_text_and_limits(self):
        init, listed = self.rpc(("tools/list", {}))
        instr, desc = init["instructions"], listed["tools"][0]["description"]
        self.assertTrue(instr.startswith(part("CORE")))
        self.assertIn(part("FULL RULES"), desc)
        self.assertIn("D-005 Dark mode in the shop (maybe) [style]", instr)
        self.assertLessEqual(len(instr), 4000)
        self.assertLessEqual(len(desc), 16000)

    def test_index_once(self):
        (self.tmp / "home" / ".claude" / "CLAUDE.md").write_text(SHORT, encoding="utf-8")
        self.assertEqual(self.script("hook").stdout, "")
        text = self.store.read_text(encoding="utf-8")
        many = "".join(f"## D-{i:03d} Made-up filler entry number {i} here\n- Date: 2026-01-01\n- Author: assistant\n"
                       f"- Scope: all\n- Status: active\n- Topics: style\n- Keywords: filler\n- Summary: none.\n" for i in range(10, 90))
        self.store.write_text(text + "\n" + many, encoding="utf-8")
        self.assertEqual(self.script("reindex", str(self.store)).returncode, 0)
        self.assertNotIn("D-005", self.rpc()[0]["instructions"])
        self.assertIn("D-005", self.script("hook").stdout)

    def test_find_show_area(self):
        self.assertIn("## D-001", self.tool(action="find", query="commit")[0])
        self.assertIn('Words: "maybe the shop', self.tool(action="show", id="D-005")[0])
        area = self.tool(action="area", query="release")[0]
        self.assertIn("## D-004", area)
        self.assertIn("## D-002", area)   # topic "all"
        self.assertNotIn("## D-005", area)

    def test_record_conflict_and_settle(self):
        args = dict(action="record", store="project", title="Commit language in the docs", scope="project docs",
                    topics="workflow", keywords="git, commit, language", summary="German commit messages in docs.",
                    message="From now on write commit messages in German in the docs. Go on now.",
                    words="write commit messages in German in the docs")
        before = self.store.read_text(encoding="utf-8")
        text, failed = self.tool(**args)
        self.assertTrue(failed)
        self.assertIn("[project D-001]", text)
        self.assertEqual(self.store.read_text(encoding="utf-8"), before)
        judged = [{"id": i, "verdict": "conflicts" if i == "D-001" else "fits"}
                  for i in re.findall(r"\[project (D-\d+)\]", text)]
        text, failed = self.tool(judged=judged, **args)
        self.assertFalse(failed, text)
        self.assertIn("CONFLICT", text)
        self.assertIn("Go on now.", text)   # the sentence not handled yet
        self.assertEqual(self.script("check", str(self.store)).returncode, 1)
        self.assertIn("OPEN CONFLICT", self.rpc()[0]["instructions"])
        new = re.search(r"Recorded project (D-\d+)", text).group(1)
        self.assertTrue(self.tool(action="settle", id=new, keep="new")[1])   # no answer, no settling
        text, failed = self.tool(action="settle", id=new, keep="new", words="yes, German in the docs from now on",
                                 summary="Commit messages in the docs are German.")
        self.assertFalse(failed, text)
        after = self.store.read_text(encoding="utf-8")
        self.assertNotIn("## D-001", after)
        self.assertIn("## D-006 Commit messages: German", after)   # the commented example survives
        self.assertEqual(self.script("check", str(self.store)).returncode, 0, after)

    def test_record_refuses(self):
        base = dict(action="record", store="general", title="Tone", scope="all", topics="style", keywords="tone",
                    summary="Be plain.", message="please keep a plain tone", words="keep a plain tone")
        for change in (dict(words="be terse always"), dict(title="x" * 61), dict(keywords=""),
                       dict(store="elsewhere")):
            self.assertTrue(self.tool(**dict(base, **change))[1], change)
        text, failed = self.tool(**dict(base, summary="Plain.\n## D-099 injected <x>", status="maybe"))
        self.assertFalse(failed, text)
        store = (self.tmp / "home" / ".claude" / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertNotIn("\n## D-099", store)
        self.assertIn("## D-001 Tone (maybe)", store)


class Update(Base):
    def update(self, block):
        self.env.pop("DECISIONS_NO_UPDATE")
        raw = self.tmp / "raw"
        raw.mkdir()
        (raw / "VERSION").write_text("9.0.0\n")
        newer = (KIT / "INSTRUCTIONS.md").read_text(encoding="utf-8")
        (raw / "INSTRUCTIONS.md").write_text(re.sub(r"Kit version: [\d.]+\.", "Kit version: 9.0.0.", newer))
        (raw / "CHANGELOG.md").write_text("## 9.0.0\n\n- made up\n")
        self.env["DECISIONS_KIT_RAW"] = raw.as_uri() + "/"
        installed = self.tmp / "installed"
        installed.mkdir()
        shutil.copy(KIT / "hooks" / "decisions.py", installed)
        (installed / "INSTRUCTIONS.md").write_text("old text")
        target = self.tmp / "home" / ".claude" / "CLAUDE.md"
        target.write_text("before\n" + block + "\nafter\n", encoding="utf-8")
        out = self.script("update", "--force", path=installed / "decisions.py").stdout
        return out, target.read_text(encoding="utf-8"), sorted(p.name for p in installed.iterdir())

    def test_full_block(self):
        out, text, files = self.update(BLOCK)
        self.assertIn("Kit version: 9.0.0", text)
        self.assertIn("===== FULL RULES: END =====", text)
        self.assertEqual(files, ["INSTRUCTIONS.md", "decisions.py"])

    def test_server_install_stays_short(self):
        out, text, files = self.update(SHORT)
        self.assertEqual(text, "before\n" + SHORT.replace("0.9.0", "9.0.0") + "\nafter\n")
        self.assertIn("9.0.0", (self.tmp / "installed" / "INSTRUCTIONS.md").read_text())
        self.assertNotIn("decisions_mcp.py", files)   # text only, never code

    def test_split_copy_left_alone(self):
        split = BLOCK.split("===== FULL RULES: START")[0] + "===================== DECISION STORE: END ====================="
        out, text, _ = self.update(split.replace("Kit version: 1.4.0", "Kit version: 1.0.0"))
        self.assertIn("split", out)
        self.assertNotIn("9.0.0", text)


if __name__ == "__main__":
    unittest.main()
