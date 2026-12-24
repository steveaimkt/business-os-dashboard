#!/usr/bin/env python3
"""자료 검사: 파일 모양, 이름 연결, 비밀값과 개인 번호. 읽기만 한다.

쓰는 법: python3 scripts/check.py [폴더]   (기본: data, 없으면 data.example)
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = ["config", "today", "jobs", "alerts", "agents", "knowledge", "business", "finance"]
SECRET = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[\w-]{10,}"
    r"|AIza[\w-]{30,}|eyJ[\w-]{20,}\.[\w-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY|postgres(?:ql)?://\S+:\S+@")
PERSONAL = re.compile(r"\b\d{6}-[1-8]\d{6}\b|\b\d{3}-\d{2}-\d{5}\b|\b(?:\d{4}[- ]){3}\d{4}\b|\b\d{10,}\b")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CYCLES = {"always", "daily", "weekly", "monthly", "unknown"}
# 파일마다 목록 이름과, 줄마다 꼭 있어야 할 칸
ROWS = {
    "config": {"devices": ["id", "name", "color"]},
    "today": {"schedule": ["date", "t"], "todos": ["t"], "decisions": ["t"]},
    "jobs": {"jobs": ["name", "device", "cycle"]},
    "alerts": {"destinations": ["id", "name"], "alerts": ["name", "from", "to"], "overlaps": ["name", "items"]},
    "agents": {"items": ["name", "kind", "device"]},
    "knowledge": {"sources": ["name"], "readers": ["name"]},
    "business": {"months": ["m", "target"], "lines": ["name"]},
    "finance": {"receivables": ["name", "amount"], "fixed": ["name", "amount"], "taxes": ["date", "t"]},
}
NUMBERS = ["amount", "target", "actual", "uses30", "count", "estimate", "missing"]


def check(folder):
    err, d = [], {}
    for n in NAMES:
        p = pathlib.Path(folder) / f"{n}.json"
        if not p.exists():
            err.append(f"{n}.json 이 없습니다"); continue
        raw = p.read_text(encoding="utf8")
        for i, line in enumerate(raw.splitlines(), 1):  # 값은 화면에 찍지 않고 줄 번호만 알린다
            if SECRET.search(line): err.append(f"{n}.json {i}줄: 토큰이나 비밀번호로 보이는 값")
            if PERSONAL.search(line): err.append(f"{n}.json {i}줄: 계좌 · 카드 · 주민 · 사업자 번호로 보이는 값")
        try:
            d[n] = json.loads(raw)
        except ValueError as e:
            err.append(f"{n}.json 을 읽을 수 없습니다: {e}"); continue
        if not isinstance(d[n], dict):
            err.append(f"{n}.json 은 {{ }} 로 시작해야 합니다"); d.pop(n); continue
        for key, need in ROWS[n].items():
            rows = d[n].get(key)
            if not isinstance(rows, list):
                err.append(f"{n}.json 의 {key} 는 목록 [ ] 이어야 합니다"); d[n][key] = []; continue
            for i, r in enumerate(rows, 1):
                if not isinstance(r, dict):
                    err.append(f"{n}.json {key} {i}번째: {{ }} 모양이 아닙니다"); continue
                for f in need:
                    if r.get(f) in (None, ""): err.append(f"{n}.json {key} {i}번째: {f} 가 비었습니다")
                for f in NUMBERS:
                    if r.get(f) is not None and (isinstance(r[f], bool) or not isinstance(r[f], (int, float))):
                        err.append(f"{n}.json {key} {i}번째: {f} 는 따옴표 없는 숫자나 null 이어야 합니다")
                for f in ["date", "due", "last"]:
                    if r.get(f) and not DAY.match(str(r[f])): err.append(f"{n}.json {key} {i}번째: {f} 는 2027-01-31 모양이어야 합니다")
            d[n][key] = [r for r in rows if isinstance(r, dict)]
    if len(d) < len(NAMES):
        return err
    for f in ["title", "asOf"]:
        if not d["config"].get(f): err.append(f"config.json 의 {f} 가 비었습니다")
    if not isinstance(d["knowledge"].get("store"), dict): err.append("knowledge.json 의 store 가 없습니다")
    b = d["finance"].get("balance")
    if b is not None and (isinstance(b, bool) or not isinstance(b, (int, float))): err.append("finance.json 의 balance 는 숫자나 null 이어야 합니다")
    dev = {x.get("id") for x in d["config"]["devices"]}
    to = {x.get("id") for x in d["alerts"]["destinations"]}
    jobs = {x.get("name") for x in d["jobs"]["jobs"]}
    for j in d["jobs"]["jobs"]:
        if j.get("device") not in dev: err.append(f"jobs.json 「{j.get('name')}」: 없는 기기 {j.get('device')}")
        if j.get("cycle") not in CYCLES: err.append(f"jobs.json 「{j.get('name')}」: cycle 은 {', '.join(sorted(CYCLES))} 중 하나")
    for a in d["alerts"]["alerts"]:
        if a.get("from") not in dev: err.append(f"alerts.json 「{a.get('name')}」: 없는 기기 {a.get('from')}")
        if a.get("to") not in to: err.append(f"alerts.json 「{a.get('name')}」: 없는 받는 곳 {a.get('to')}")
    for a in d["agents"]["items"]:
        if a.get("device") not in dev: err.append(f"agents.json 「{a.get('name')}」: 없는 기기 {a.get('device')}")
    lines = {x.get("name") for x in d["business"]["lines"]}
    teams = d["agents"].get("teams", [])  # 없어도 됩니다
    if not isinstance(teams, list): err.append("agents.json 의 teams 는 목록 [ ] 이어야 합니다"); teams = []
    for i, t in enumerate(teams, 1):
        if not isinstance(t, dict) or not t.get("name"): err.append(f"agents.json teams {i}번째: name 이 비었습니다"); continue
        if t.get("device") not in dev: err.append(f"agents.json 팀 「{t['name']}」: 없는 기기 {t.get('device')}")
        if t.get("line") and t["line"] not in lines: err.append(f"agents.json 팀 「{t['name']}」: business.json 에 없는 사업 「{t['line']}」")
        m = t.get("members", [])
        if not isinstance(m, list) or any(not isinstance(x, dict) or not x.get("name") for x in m): err.append(f"agents.json 팀 「{t['name']}」: members 는 name 이 있는 목록이어야 합니다")
    for l in d["business"]["lines"]:
        for j in l.get("jobs") or []:
            if j not in jobs: err.append(f"business.json 「{l.get('name')}」: jobs.json 에 없는 업무 「{j}」")
        if not isinstance(l.get("next", []), list): err.append(f"business.json 「{l.get('name')}」: next 는 목록 [ ] 이어야 합니다")
    return err


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else (ROOT / "data" if (ROOT / "data").exists() else ROOT / "data.example")
    e = check(folder)
    print("\n".join("[고칠 것] " + x for x in e) if e else f"통과: {folder}")
    sys.exit(1 if e else 0)
