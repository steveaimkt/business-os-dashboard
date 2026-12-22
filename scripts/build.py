#!/usr/bin/env python3
"""data/*.json 을 template/index.html 에 넣어 dist/index.html 한 파일로 만든다.

쓰는 법:
  python3 scripts/build.py --init   # data.example 을 data 로 복사 (이미 있는 파일은 건드리지 않음)
  python3 scripts/build.py          # 검사하고 만들기. data 폴더가 없으면 예시 자료로 만든다
"""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check import NAMES, check

ROOT = pathlib.Path(__file__).resolve().parent.parent
EX, DATA = ROOT / "data.example", ROOT / "data"

if "--init" in sys.argv:
    DATA.mkdir(exist_ok=True)
    for n in NAMES:
        if not (DATA / f"{n}.json").exists():
            shutil.copy(EX / f"{n}.json", DATA)
    print("data 폴더를 준비했습니다. 이제 data/*.json 을 내 자료로 바꾸세요.")
    sys.exit()

src = DATA if DATA.exists() else EX
errors = check(src)
if errors:
    print("\n".join("[고칠 것] " + e for e in errors))
    sys.exit(1)
d = {n: json.loads((src / f"{n}.json").read_text(encoding="utf8")) for n in NAMES}
d["example"] = src == EX
html = (ROOT / "template" / "index.html").read_text(encoding="utf8")
blob = json.dumps(d, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
out = ROOT / "dist" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(html.replace("__DATA__", blob, 1), encoding="utf8")
print(f"만들었습니다: {out} ({'예시 자료' if d['example'] else '내 자료'})")
