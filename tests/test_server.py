"""서버 확인: 거절해야 할 요청을 거절하는지, 랭킹이 멈추지 않는지. python3 -m unittest discover tests
진짜 랭킹·비밀 키를 건드리지 않게 코드만 임시 폴더에 복사해 띄움."""
import http.client, json, pathlib, shutil, sys, tempfile, threading, time, unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parent.parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix="maeiltool-test-")).resolve()
for d in ("api", "core"):
    shutil.copytree(ROOT / d, TMP / d, ignore=shutil.ignore_patterns("__pycache__"))
for f in ("server.py", "config.py"):
    shutil.copy(ROOT / f, TMP / f)
(TMP / "dist/calc").mkdir(parents=True)
(TMP / "dist/index.html").write_text("<p>home</p>")
(TMP / "dist/calc/index.html").write_text("<p>calc</p>")
(TMP / "dist/404.html").write_text("<p>none</p>")
sys.path.insert(0, str(TMP))
import server
from api import codes, games, ranking, sign
from api.common import kst_day
from core import daily_games, make10, sudoku

ORIGIN = "https://maeiltool.com"
DEV_A, DEV_B = "a" * 16, "b" * 16
GAME_PATHS = ("daily", "score", "name", "sd", "ty", "pl", "rx", "pz", "mt", "stamp", "jm")


def early_token(g, sec):
    """sec초 전에 시작한 판의 시작 표"""
    now = time.time()
    with mock.patch.object(sign.time, "time", return_value=now - sec):
        return sign.start_token(g, kst_day())


def sort_moves(board):
    """색 정렬 판을 다 모으는 수"""
    seen = set()
    def dfs(T, path):
        if all(daily_games._st_solved(t) for t in T): return path
        if T in seen: return None
        seen.add(T)
        for a in range(len(T)):
            if daily_games._st_solved(T[a]): continue
            for b in range(len(T)):
                if not daily_games._st_can(T, a, b): continue
                n = min(daily_games._st_top_run(T[a]), daily_games.ST_CAP - len(T[b]))
                U = list(T); U[b] += T[a][-n:]; U[a] = T[a][:-n]
                r = dfs(tuple(U), path + chr(97 + a) + chr(97 + b))
                if r is not None: return r
    return dfs(tuple(board), "")


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert ranking.GAMES_DB.is_relative_to(TMP) and sign.CHALLENGE_KEY_FILE.is_relative_to(TMP)
        cls.srv = server.Server(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close(); shutil.rmtree(TMP)

    ip = 0

    def setUp(self):
        ServerTest.ip += 1   # 확인마다 다른 방문자라 횟수 제한이 서로 섞이지 않음

    def call(self, method, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=10)
        raw = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
        c.request(method, path, raw, {"CF-Connecting-IP": f"198.51.100.{ServerTest.ip}", **{k.replace("_", "-"): v for k, v in headers.items()}})
        r = c.getresponse(); data = r.read(); c.close()
        return r, data

    def post(self, name, body, origin=ORIGIN):
        r, data = self.call("POST", "/api/" + name, body, **({"Origin": origin} if origin else {}))
        return r.status, json.loads(data) if data[:1] in (b"{", b"[") else data

    # ---- 들어오면 안 되는 요청 ----
    def test_other_sites_are_refused(self):
        for p in (*GAME_PATHS, "challenge"):
            for origin in (None, "https://evil.example", "https://maeiltool.com.evil.example"):
                self.assertEqual(self.post(p, {}, origin)[0], 403, (p, origin))
        self.assertEqual(self.post("gif", b"x", "https://evil.example")[0], 403)

    def test_broken_bodies_are_refused(self):
        for p in GAME_PATHS:
            for body in (b"{", b"[]", b"1"):
                self.assertEqual(self.post(p, body)[0], 400, (p, body))
            self.assertEqual(self.post(p, b" " * 30000)[0], 403, p)

    def test_lists_instead_of_text_are_refused(self):
        for path in GAME_PATHS:
            for k in ("tok", "diff", "g", "lang", "op"):
                with self.subTest(path=path, field=k):
                    self.assertEqual(self.post(path, {k: [1]})[0], 400)

    def test_wrong_values_are_refused(self):
        bad = {"tok": "20260101.1.AAAAAAAAAAAAAAAA", "d": DEV_A, "name": "가나", "moves": "x", "t": 1, "g": "merge", "diff": "easy", "lang": "ko", "ws": ["가"], "times": [200] * 5}
        for p in ("score", "sd", "ty", "pl", "rx", "jm"):
            self.assertEqual(self.post(p, bad)[0], 400, p)
        for g in ("' OR 1=1 --", "../make10", "sudoku-"):
            self.assertEqual(self.call("GET", "/api/rank?g=" + g.replace(" ", "%20"))[0].status, 400, g)

    def test_files_outside_dist_are_hidden(self):
        for p in ("/../config.py", "/%2e%2e/config.py", "/..%2fdata/challenge.key", "/server.py", "/data/games.db"):
            self.assertEqual(self.call("GET", p)[0].status, 404, p)

    def test_security_headers_and_redirects(self):
        r, _ = self.call("GET", "/")
        self.assertEqual(r.status, 200)
        for h in ("Content-Security-Policy", "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy", "Permissions-Policy"):
            self.assertTrue(r.getheader(h), h)
        self.assertEqual(self.call("GET", "/tools/make-10/")[0].getheader("Location"), "/games/make-10/")
        self.assertEqual(self.call("GET", "/calc/", CF_Visitor='{"scheme":"http"}')[0].getheader("Location"), "https://maeiltool.com/calc/")

    # ---- 점수 확인 ----
    def reaction(self, tok, dev, times, name="가나"):
        return self.post("rx", {"tok": tok, "times": times, "name": name, "d": dev})

    def test_reaction_score_needs_real_time(self):
        times = [250, 260, 270, 280, 290]
        self.assertEqual(self.reaction(early_token("reaction", 0), DEV_A, times)[0], 400)   # 시작하자마자 다섯 판
        tok = early_token("reaction", 30)
        self.assertEqual(self.reaction(tok[:-1] + ("A" if tok[-1] != "A" else "B"), DEV_A, times)[0], 400)   # 고친 시작 표
        self.assertEqual(self.reaction(tok, "nope", times)[0], 400)
        self.assertEqual(self.reaction(tok, DEV_A, [50] * 5)[0], 400)
        st, d = self.reaction(tok, DEV_A, times)
        self.assertEqual((st, d["avg"], d["me"]["rank"]), (200, 270, 1))
        self.assertEqual(self.reaction(tok, DEV_A, [400, 410, 420, 430, 440])[1]["me"]["score"], 270)   # 더 나쁜 기록은 덮지 않음

    def finish(self, path, body):
        """다 끝낸 판을 내면 이 기기가 랭킹에 올라야 함"""
        st, d = self.post(path, body | {"name": "가나", "d": DEV_A})
        self.assertEqual((st, d.get("me") and d["me"]["name"]), (200, "가나"), d)
        return d

    def test_every_game_reaches_the_ranking(self):
        day = kst_day()
        for diff in games.SD_DIFFS:
            with self.subTest(game="sudoku", diff=diff):
                self.finish("sd", {"tok": early_token("sudoku-" + diff, 200), "diff": diff, "grid": list(sudoku.sd_solution(day, diff)), "t": 190})
        for lang in ("ko", "en"):
            with self.subTest(game="typing", lang=lang):
                self.finish("ty", {"tok": early_token("typing-" + lang, 200), "lang": lang, "typed": list(games.ty_lines(lang, day)), "ms": 180000})
        with self.subTest(game="make10"):
            g, C = make10.m10_board(games.m10_seed(day), day), make10.M10_COLS
            box = next([r, c, r, e] for r in range(make10.M10_ROWS) for c in range(C) for e in range(c, C) if sum(g[r * C + c:r * C + e + 1]) == 10)
            self.finish("score", {"tok": early_token("make10", 30), "moves": [box], "left": 0})
        with self.subTest(game="merge"):
            move = next(m for m in "UDLR" if daily_games.mg_replay(games.pl_seed("merge", day), m) is not None)
            self.finish("pl", {"g": "merge", "tok": early_token("merge", 30), "moves": move})
        with self.subTest(game="sort"):
            self.finish("pl", {"g": "sort", "tok": early_token("sort", 600), "moves": sort_moves(daily_games.st_board(games.pl_seed("sort", day)))})
        with self.subTest(game="sort stage"):
            st, d = self.post("pl", {"g": "stage", "lv": 1, "seed": 7, "moves": sort_moves(daily_games.st_make(1, 7)), "name": "가나", "d": DEV_A})
            self.assertEqual((st, d["year"]["me"]["score"]), (200, 1))
        with self.subTest(game="nono"):
            sol = games.pz_board("nono", day)["sol"]
            self.finish("pz", {"g": "nono", "tok": early_token("nono", 200), "ans": sol, "t": 190, "log": "".join(f"{i:02d}" for i, x in enumerate(sol) if x == "1")})
        with self.subTest(game="word guess"):
            self.finish("jm", {"tok": early_token("jamo", 60), "ws": [games.jm_word(day)[0]], "t": 50})
        with self.subTest(game="match"):
            tok = early_token("match", 100); f = games.mt_state(tok, time.time())["f"]
            for card in range(games.MT_N // 2):
                for i in [i for i, x in enumerate(f) if x == card]: last = self.post("mt", {"tok": tok, "i": i})[1]
            self.assertTrue(last["done"])
            self.assertEqual(self.finish("pz", {"g": "match", "tok": tok, "t": 90})["s"], 10090)
        # 답을 만들기 어려운 게임은 답 확인만 통과시키고 저장까지 봄
        for g in ("stroke", "words-ko", "words-en"):
            with self.subTest(game=g), mock.patch.object(games, "pz_check", return_value=True):
                self.finish("pz", {"g": g, "tok": early_token(g, 200), "t": 190})
        for g in ("blocks", "tiles"):
            with self.subTest(game=g), mock.patch.object(games, "pl_score", return_value=50):
                self.finish("pl", {"g": g, "tok": early_token(g, 200), "moves": "000"})

    def test_full_day_does_not_stop_ranking(self):
        """하루 상한이 찼을 때 꼴찌보다 나쁜 기록이 오면 예전에는 랭킹 전체가 멈췄음"""
        day, done = "20260102", []
        with mock.patch.object(ranking, "DAY_CAP", 1):
            ranking.save_score("make10", day, DEV_A, "가나", 50, 1)
            t = threading.Thread(target=lambda: done.append(ranking.save_score("make10", day, DEV_B, "다라", 10, 2)), daemon=True)
            t.start(); t.join(5)
        self.assertTrue(done, "랭킹이 멈춤")
        self.assertTrue(done[0]["full"])
        self.assertEqual(ranking.ranking("make10", day)["total"], 1)

    def test_challenge_link_cannot_be_edited(self):
        c = self.post("challenge", {"k": "reaction", "v": 268})[1]["c"]
        self.assertEqual(self.call("GET", f"/api/challenge?k=reaction&c={c}")[0].status, 200)
        self.assertEqual(self.call("GET", f"/api/challenge?k=reaction&c={c.replace('268.', '100.')}")[0].status, 400)

    # ---- 이어받기 코드 ----
    def test_restore_code_locks_after_wrong_pins(self):
        dev = "c" * 16
        self.assertEqual(self.post("stamp", {"op": "code", "d": dev, "days": ""})[0], 400)   # 비밀번호 없이는 못 만듦
        code = self.post("stamp", {"op": "code", "d": dev, "days": "", "pin": "1234"})[1]["code"]
        self.assertEqual(self.post("stamp", {"op": "restore", "code": code, "pin": "1234"})[1]["d"], dev)
        for _ in range(codes.PIN_TRIES):
            self.assertEqual(self.post("stamp", {"op": "restore", "code": code, "pin": "9999"})[0], 404)
        self.assertEqual(self.post("stamp", {"op": "restore", "code": code, "pin": "1234"})[0], 423)

    # ---- 횟수 제한 ----
    def test_hourly_limits(self):
        for i in range(games.RANK_HOURLY):
            self.assertEqual(self.post("score", {})[0], 400)
        self.assertEqual(self.post("score", {})[0], 429)

    def test_match_boards_per_visitor(self):
        with mock.patch.object(games, "MT_HOURLY", 2):
            toks = [early_token("match", s) for s in (1, 2, 3)]
            got = [self.post("mt", {"tok": t, "i": 0})[0] for t in toks]
            self.assertEqual(got, [200, 200, 429])
            self.assertEqual(self.post("mt", {"tok": toks[0], "i": 1})[0], 200)   # 하던 판은 이어서 함


if __name__ == "__main__":
    unittest.main()
