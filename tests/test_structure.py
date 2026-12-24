"""구조 확인: 부르는 방향과 등록 누락 (GUIDE.md "코드 정리 규칙"). python3 -m unittest discover tests"""
import ast, pathlib, re, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# 폴더마다 불러도 되는 우리 코드. server → api → core, build → pages → core
ALLOWED = {"core": {"core"}, "api": {"api", "core"}, "pages": {"pages", "core", "config"},
           "server.py": {"api", "config"}, "build.py": {"pages", "config"}}
OURS = {"api", "build", "config", "core", "fetch_rates", "pages", "server"}
IMPURE = {"http", "os", "secrets", "socket", "sqlite3", "subprocess", "time", "urllib"}   # core/는 시간·DB·네트워크·비밀 키를 읽지 않음


def files(area):
    return [ROOT / area] if area.endswith(".py") else sorted((ROOT / area).glob("*.py"))


def imports(f):
    for n in ast.walk(ast.parse(f.read_text())):
        if isinstance(n, ast.Import): yield from (a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom): yield n.module


class StructureTest(unittest.TestCase):
    def test_import_direction(self):
        for area, ok in ALLOWED.items():
            for f in files(area):
                used = {m.split(".")[0] for m in imports(f)} & OURS
                self.assertLessEqual(used, ok, f.relative_to(ROOT))

    def test_no_import_cycles(self):
        for area in ("api", "core", "pages"):
            graph = {f"{area}.{f.stem}": {m for m in imports(f) if m.startswith(area + ".")} for f in files(area)}
            while graph:
                free = {k for k, v in graph.items() if not v & graph.keys()}
                self.assertTrue(free, f"서로 부르는 파일: {sorted(graph)}")
                graph = {k: v for k, v in graph.items() if k not in free}

    def test_core_is_pure(self):
        for f in files("core"):
            self.assertFalse({m.split(".")[0] for m in imports(f)} & IMPURE, f.name)

    def test_every_page_is_registered(self):
        from pages import catalog as c
        pages = c.CALCS + c.LIFE + c.DAILY + c.PLAY + c.TOOLS + c.GAMES + c.HIDDEN_LIFE + c.HIDDEN_DAILY
        slugs, paths = [p["slug"] for p in pages], [p["path"] for p in pages]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertEqual(len(paths), len(set(paths)))
        shown = {p["slug"] for p in pages} - {p["slug"] for p in c.HIDDEN_LIFE + c.HIDDEN_DAILY}
        for s, to in c.NEXT.items():
            self.assertIn(s, slugs)
            if s in shown: self.assertLessEqual(set(to), shown, f"{s}의 이어서 쓰기에 없는 쪽")
        for p in pages:
            self.assertRegex(p["path"], r"^/(calc|tools|games)/[a-z0-9-]+/$")
            for s in p["scripts"]:
                self.assertTrue((ROOT / "assets" / s).exists() or s == "taxtable.js", s)

    def test_secrets_stay_out_of_git(self):
        ignored = (ROOT / ".gitignore").read_text().split("\n")
        for f in ("logs/", ".env", "data/challenge.key", "data/games.db", "data/exclude_ips.txt", "backups/", "graphify-out/"):
            self.assertIn(f, ignored)


if __name__ == "__main__":
    unittest.main()
