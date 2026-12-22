#!/usr/bin/env python3
"""이 컴퓨터의 클로드 코드 스킬 · 에이전트와 맥 예약 작업 이름을 data 에 더한다 (선택).

이름과 설명 첫 줄, 예약 시각만 읽는다. 명령어, 환경 변수, 대화 내용은 읽지 않는다.
이미 있는 줄은 바꾸지 않고 없는 것만 더한다. 밖으로 보내는 것은 없다.

쓰는 법: python3 scripts/collect.py --device laptop [--dry]
"""
import argparse, json, pathlib, plistlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = pathlib.Path.home()
a = argparse.ArgumentParser()
a.add_argument("--device", required=True, help="config.json 의 기기 id")
a.add_argument("--dry", action="store_true", help="세기만 하고 쓰지 않음")
a = a.parse_args()
DATA = ROOT / "data"
if not DATA.exists():
    raise SystemExit("먼저 python3 scripts/build.py --init 을 실행하세요.")
load = lambda n: json.loads((DATA / f"{n}.json").read_text(encoding="utf8"))
if a.device not in {d["id"] for d in load("config")["devices"]}:
    raise SystemExit(f"config.json 에 없는 기기입니다: {a.device}")


def desc(p):
    m = re.search(r"^description:[ \t]*[>|]?-?[ \t]*\n?[ \t]*(.+)$", p.read_text(encoding="utf8", errors="ignore"), re.M)
    return m.group(1).strip().strip("\"'")[:60] if m else ""


def when(c):
    if isinstance(c, list):
        c = c[0] if len(c) == 1 else None
    if not isinstance(c, dict) or "Hour" not in c:
        return "unknown", ""
    t = f"{c['Hour']:02d}:{c.get('Minute', 0):02d}"
    if "Weekday" in c: return "weekly", "일월화수목금토일"[c["Weekday"]] + " " + t
    if "Day" in c: return "monthly", f"{c['Day']}일 {t}"
    return "daily", t


items = [{"name": p.parent.name, "kind": "스킬", "device": a.device, "uses30": None, "desc": desc(p)} for p in sorted(HOME.glob(".claude/skills/*/SKILL.md")) if p.is_file()]
items += [{"name": p.stem, "kind": "에이전트", "device": a.device, "uses30": None, "desc": desc(p)} for p in sorted(HOME.glob(".claude/agents/*.md")) if p.is_file()]
jobs = []
for p in sorted(HOME.glob("Library/LaunchAgents/*.plist")):
    try:
        d = plistlib.loads(p.read_bytes())
    except Exception:
        continue
    if "StartCalendarInterval" in d: cyc, w = when(d["StartCalendarInterval"])
    elif "StartInterval" in d: cyc, w = "always", f"{max(1, d['StartInterval'] // 60)}분마다"
    elif d.get("KeepAlive"): cyc, w = "always", "늘 켜짐"
    else: cyc, w = "unknown", ""
    jobs.append({"name": d.get("Label", p.stem), "device": a.device, "cycle": cyc, "when": w, "out": "", "off": bool(d.get("Disabled"))})


def add(name, key, new, ident):
    d = load(name); have = {ident(x) for x in d[key]}
    fresh = [x for x in new if ident(x) not in have]
    if not a.dry and fresh:
        d[key] += fresh
        (DATA / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"{name}.json: 찾음 {len(new)}개, {'더할 것' if a.dry else '더함'} {len(fresh)}개")


add("agents", "items", items, lambda x: (x["name"], x["kind"], x["device"]))
add("jobs", "jobs", jobs, lambda x: (x["name"], x["device"]))
