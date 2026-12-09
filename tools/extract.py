"""OOC 보관함 아티팩트 HTML에서 공개용 data.json을 만든다.

사용법: python3 tools/extract.py <아티팩트 index.html 경로> <출력 data.json 경로>
바뀐 내용이 없으면 파일을 건드리지 않고 "unchanged"를 출력한다.
"""
import json
import re
import sys
from datetime import datetime, timezone

src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding="utf-8").read()
m = re.search(r'<script type="application/json" id="data"[^>]*>([\s\S]*?)</script>', html)
if not m:
    sys.exit("데이터 블록을 찾지 못했어요")
state = json.loads(m.group(1))

items = []
for i in state.get("items", []):
    if i.get("sample"):
        continue
    o = {"id": str(i.get("id")), "title": i.get("title", ""), "cat": i.get("cat", ""),
         "note": i.get("note", ""), "body": i.get("body", ""), "fav": bool(i.get("fav"))}
    if i.get("rating"):
        o["rating"] = i["rating"]
    if i.get("review"):
        o["review"] = i["review"]
    if isinstance(i.get("vers"), list) and len(i["vers"]) > 1:
        o["vers"] = [{"t": v.get("t", ""), "b": v.get("b", "")} for v in i["vers"]]
    items.append(o)

try:
    old = json.load(open(out, encoding="utf-8"))
    if old.get("items") == items:
        print("unchanged")
        sys.exit(0)
except (FileNotFoundError, ValueError):
    pass

data = {"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "items": items}
with open(out, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print(f"updated {len(items)} items")
