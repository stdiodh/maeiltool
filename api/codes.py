"""도장과 이어받기 코드 (POST /api/stamp): 코드 만들기·합치기·되살리기, 비밀번호 확인과 잠금."""
import collections, datetime, hmac, re, secrets
from api.common import client_ip, kst_day, lock, over_limit
from api.ranking import GAMES_DB, db_lock, db, rare
from api.sign import dev_ok, keyed
from core import dailyset, namefilter

STAMP_FROM = "20261205"   # 도장이 생긴 날. 이보다 앞선 날짜는 받지 않음
CODE_ABC = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"   # 헷갈리는 0·O·1·I·L 뺌. 8자리 = 약 8,500억 가지
_code_ips = collections.defaultdict(list)
_code_fails = []          # 모든 곳에서 틀린 되살리기 (여러 IP로 나눠 맞히기를 막음)
CODE_FAIL_GLOBAL = 300    # 한 시간에 이보다 많이 틀리면 잠시 모두 막음
PIN_TRIES, PIN_LOCK = 5, 86400   # 한 코드에 비밀번호를 5번 틀리면 하루 잠금

def pin_hash(code, pin):
    return keyed(f"pin|{code}|{pin}").hex()[:32]

def new_code(c):
    for _ in range(8):
        code = "".join(secrets.choice(CODE_ABC) for _ in range(8))
        if not c.execute("SELECT 1 FROM codes WHERE code=?", (code,)).fetchone(): return code
    raise RuntimeError("code")

def clean_days(v, today):
    """브라우저가 보낸 도장 날짜 목록(YYYYMMDD를 이어 붙인 글자)을 확인해 정렬된 겹치지 않는 목록으로"""
    if not isinstance(v, str) or len(v) > 8 * 400 or len(v) % 8 or (v and not v.isdigit()): return None   # 도장이 아직 없는 기기는 빈 글자
    out = set()
    for i in range(0, len(v), 8):
        d = v[i:i + 8]
        try: datetime.datetime.strptime(d, "%Y%m%d")
        except ValueError: return None
        if STAMP_FROM <= d <= today: out.add(d)
    return sorted(out)

class CodeApi:
    def stamp_post(self, d, now):
        """도장과 이어받기 코드.
        {op: get, d} → 서버가 센 도장 {n, run, tier, code}. {op: code, d, days} → 코드를 만들거나 있던 코드를 돌려줌(이 기기 도장 날짜도 저장).
        {op: sync, d, days} → 코드가 있는 기기의 도장 날짜를 합침. {op: restore, code, pin} → 그 코드의 기기 번호·도장 날짜·닉네임 (IP당 시간당 10번)
        {op: rotate, d, pin, days} → 새 코드와 새 비밀번호로 바꿈 (예전 코드는 바로 못 씀).
        코드를 새로 만들 때와 바꿀 때는 비밀번호 4자리가 꼭 있어야 하고, 되살릴 때 코드와 비밀번호가 둘 다 맞아야 함"""
        op, dev, today = d.get("op"), d.get("d"), kst_day()
        if op == "restore":
            ip = client_ip(self)
            if over_limit(_code_ips, ip, 10): return self.send_json(429, {})
            with lock:
                _code_fails[:] = [t for t in _code_fails if now - t < 3600]
                if len(_code_fails) >= CODE_FAIL_GLOBAL: return self.send_json(429, {})
            code = re.sub(r"[\s-]", "", str(d.get("code") or "")).upper()
            pin = str(d.get("pin") or "")
            fail = lambda st, body: (_code_fails.append(now), self.send_json(st, body))[1]
            if not re.fullmatch(f"[{CODE_ABC}]{{8}}", code) or not re.fullmatch(r"\d{4}", pin): return fail(404, {})
            with db_lock, db() as c:
                row = c.execute("SELECT dev, days, pin, fails, flast FROM codes WHERE code=?", (code,)).fetchone()
                if not row: return fail(404, {})
                if (row[3] or 0) >= PIN_TRIES and now - (row[4] or 0) < PIN_LOCK: return self.send_json(423, {})
                if not row[2] or not hmac.compare_digest(row[2], pin_hash(code, pin)):
                    fails = 1 if now - (row[4] or 0) >= PIN_LOCK else (row[3] or 0) + 1
                    c.execute("UPDATE codes SET fails=?, flast=? WHERE code=?", (fails, int(now), code))
                    c.commit()
                    return fail(404, {})   # 코드가 없는 것과 같은 답 (코드가 맞았는지 알려 주지 않음)
                c.execute("UPDATE codes SET fails=0 WHERE code=?", (code,))
                st = c.execute("SELECT n, run, last FROM stamps WHERE dev=?", (row[0],)).fetchone()
                nm = c.execute("SELECT name FROM yearly WHERE dev=? ORDER BY t DESC LIMIT 1", (row[0],)).fetchone()
            name = namefilter.check(nm[0])[0] if nm else None
            return self.send_json(200, {"d": row[0], "days": row[1], "n": st[0] if st else 0, "name": name or ""})
        if not dev_ok(dev): return self.send_json(400, {})
        if op == "get":
            if not GAMES_DB.exists(): return self.send_json(200, {"n": 0, "run": 0, "tier": 0})
            with db_lock, db() as c:
                st = c.execute("SELECT n, run, last, best, wins FROM stamps WHERE dev=?", (dev,)).fetchone()
                code = c.execute("SELECT code FROM codes WHERE dev=?", (dev,)).fetchone()
            n = st[0] if st else 0
            prev = (datetime.datetime.strptime(today, "%Y%m%d") - datetime.timedelta(days=1)).strftime("%Y%m%d")
            return self.send_json(200, {"n": n, "run": st[1] if st and st[2] in (today, prev) else 0, "tier": dailyset.tier(n), "code": code[0] if code else "",
                                        "best": (st[3] or 0) if st else 0, "wins": (st[4] or 0) if st else 0, "rare": rare(st[3], st[4]) if st else ""})
        if op not in ("code", "sync", "rotate"): return self.send_json(400, {})
        pin = str(d.get("pin") or "")
        days = clean_days(d.get("days", ""), today)
        if days is None: return self.send_json(400, {})
        ip = client_ip(self)
        if over_limit(_code_ips, "w" + ip, 30): return self.send_json(429, {})
        GAMES_DB.parent.mkdir(exist_ok=True)
        with db_lock, db() as c:
            row = c.execute("SELECT code, days FROM codes WHERE dev=?", (dev,)).fetchone()
            if op == "sync" and not row: return self.send_json(200, {"code": ""})
            have = set(row[1][i:i + 8] for i in range(0, len(row[1]), 8)) if row else set()
            merged = "".join(sorted(have | set(days)))[-8 * 400:]
            if row and op != "rotate":
                c.execute("UPDATE codes SET days=?, t=? WHERE dev=?", (merged, int(now), dev))
                return self.send_json(200, {"code": row[0]})
            if not re.fullmatch(r"\d{4}", pin): return self.send_json(400, {"pin": True})   # 새 코드에는 비밀번호가 꼭 있어야 함
            code = new_code(c)
            if row: c.execute("DELETE FROM codes WHERE dev=?", (dev,))   # 새 코드로 바꾸면 예전 코드는 바로 사라짐
            c.execute("INSERT INTO codes (code, dev, days, t, pin, fails, flast) VALUES (?,?,?,?,?,0,0)", (code, dev, merged, int(now), pin_hash(code, pin)))
        return self.send_json(200, {"code": code})
