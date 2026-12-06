"""用自己抓到的 logcat 验证 TSP 签名实现是否正确。

用法：
    python3 tools/verify_capture.py capture.txt

capture.txt 需包含 App 打印的请求行，形如：

    --> POST https://cloudrivechery.mychery.com/eAppData/vehicleRealtimeData/getVehicleConditionData
    timestamp: 1796...
    nonce: ...
    {"appId":"...","data":"{\"vin\":\"...\"}","requestId":"...","sign":"..."}

脚本不会上传任何数据，全部本地计算。
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "custom_components" / "exeed"))

from api import tsp_sign  # noqa: E402


def parse(path: Path) -> list[dict]:
    blocks: list[dict] = []
    cur: dict | None = None
    for line in path.read_text(errors="replace").splitlines():
        if "--> POST" in line and "getVehicleConditionData" in line:
            cur = {"ts": None, "nonce": None, "body": None}
            blocks.append(cur)
            continue
        if cur is None or cur["body"]:
            continue
        if m := re.search(r"timestamp: (\d+)", line):
            cur["ts"] = m.group(1)
        elif m := re.search(r"nonce: ([A-Za-z0-9+\-_=]+)", line):
            cur["nonce"] = m.group(1)
        elif m := re.search(r'(\{"appId".*?"sign":"[^"]*"\})', line):
            cur["body"] = m.group(1)
    return [b for b in blocks if b["ts"] and b["nonce"] and b["body"]]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"找不到文件: {path}")
        return 2

    blocks = parse(path)
    if not blocks:
        print("没有解析到车况请求，检查 capture 内容是否包含 lion_http 请求行")
        return 1

    ok = 0
    for i, b in enumerate(blocks, 1):
        body = json.loads(b["body"])
        got = tsp_sign(body["data"], body["requestId"], b["ts"], b["nonce"])
        same = got == body.get("sign")
        ok += same
        print(f"[{i}/{len(blocks)}] requestId={body['requestId']} {'OK' if same else 'MISMATCH'}")
        if not same:
            print(f"    期望 {body.get('sign')}")
            print(f"    实得 {got}")

    print(f"{ok}/{len(blocks)} 通过")
    return 0 if ok == len(blocks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
