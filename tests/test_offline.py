"""离线测试：签名复算 + 字段映射。不需要 Home Assistant，也不会联网。

    python3 tests/test_offline.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "custom_components" / "exeed"))

import mapping  # noqa: E402
from api import eapp_sign, tsp_sign  # noqa: E402

FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  ✓ " if cond else "  ✗ ") + msg)
    if not cond:
        FAILS.append(msg)


def test_signatures() -> None:
    print("[1] TSP 签名复算（定值样本，防实现漂移）")
    fx = json.loads((ROOT / "tests" / "fixtures" / "samples.json").read_text("utf-8"))
    for i, case in enumerate(fx["requests"], 1):
        got = tsp_sign(case["data"], case["request_id"], case["timestamp"], case["nonce"])
        check(got == case["sign"], f"车况请求样本 {i} 签名一致")

    print("[2] eApp 签名格式（排序拼接 + secretKey）")
    params = {"apiCode": "/user/app/user/v1/veh/list", "appId": "202366703028179524",
              "randomstr": "abc", "timestamp": "1796500000000",
              "transationid": "202366703028179524202612060000000000000"}
    sig = eapp_sign(params)
    check(len(sig) == 44 and sig.endswith("="), "eApp 签名长度/填充正确")
    check(sig.isupper(), "eApp 签名为大写")


def test_token_normalize() -> None:
    print("[4] token 输入容错")
    from api import normalize_token

    raw = "eyJhbGciOi.eyJhdWQiOi.signature"
    check(normalize_token(raw) == raw, "裸 token 原样保留")
    check(normalize_token("Bearer " + raw) == raw, "去掉 Bearer 前缀")
    check(normalize_token(' "Bearer  ' + raw + ' " ') == raw, "去掉引号/空格/多余 Bearer")
    check(normalize_token(None) == "", "None 安全")


def test_mapping() -> None:
    print("[3] 字段映射（119 字段）")
    fx = json.loads((ROOT / "tests" / "fixtures" / "samples.json").read_text("utf-8"))
    status = fx["status"]
    check(mapping.FIELD_COUNT >= 100, f"字段表覆盖 {mapping.FIELD_COUNT} 个字段")
    enabled = [e for e in mapping.ENTITIES if not e.get("disabled", False)]
    disabled = [e for e in mapping.ENTITIES if e.get("disabled", False)]
    check(len(mapping.ENTITIES) == 119, f"实体总数 {len(mapping.ENTITIES)}")
    check(len(enabled) == 119, f"默认启用 {len(enabled)} 个")
    check(len(disabled) == 0, f"默认禁用（高级）{len(disabled)} 个")
    check({e["key"] for e in mapping.ENTITIES} == set(status),
          "119 个字段全部有实体定义（含默认禁用的高级字段）")

    got = {e["key"]: mapping.to_state(e, status) for e in mapping.ENTITIES}
    check(got["electricitySurplus"][0] == 71, "剩余电量 71%")
    check(got["oilSurplus"][0] == 53, "剩余油量 53%")
    check(got["odometer"][0] == 27738.0, "总里程 27738 km")
    check(got["leftFrontTyrekPa"][0] == 235, "左前胎压 235 kPa")
    check(got["inCarTemperature"][0] == 15.5, "车内温度 15.5°C")
    check(got["doorLock"][0] == "off", "车锁 = off（0=锁止）")
    check(got["frontLeftDoor"][0] == "off", "左前门 = off")
    check(got["online"][0] == "off", "在线 = off")
    check(str(got["chargingFlag"][0]) == "3", "未证实字段保留原始值")
    attrs = got["chargingFlag"][1]
    check(attrs.get("semantics_confirmed") is False, "未证实语义打 confirmed=False")
    check(got["comprehensiveMileage"][0] is None, "哨兵值 65535 视为未知")
    check(got["lFrontTyre"][0] == 2.4, "高级字段：左前胎压 2.4 bar")
    check(got["time"][0] == "2026-01-01 00:00:00", "车辆最后上报时间")
    adv = next(e for e in mapping.ENTITIES if e["key"] == "comprehensiveMileage")
    check(not adv.get("disabled", False), "高级实体也默认启用")
    check(any(e["key"] == "lat" and e["kind"] == "sensor" for e in mapping.ENTITIES), "纬度/经度作为 sensor 暴露")
    for e in mapping.ENTITIES:
        check("name" in e and "key" in e and e["kind"] in ("sensor", "binary"), f"实体定义完整: {e.get('key')}")


def test_trim_and_gear():
    import mapping

    full = "甲省乙市丙区某路1号某小区"
    print("[5] 地址精度裁剪 / 挡位枚举")
    check(mapping.trim_address(full, "full") == full, "完整地址原样返回")
    check(mapping.trim_address(full, "district") == "甲省乙市丙区",
          f"到区县 -> {mapping.trim_address(full, 'district')}")
    check(mapping.trim_address(full, "city") == "甲省乙市",
          f"到城市 -> {mapping.trim_address(full, 'city')}")
    check(mapping.trim_address("Some Road 1, City X, Country", "city") == "Some Road 1, City X",
          "非中文地址保留前两段")
    check(mapping.trim_address(None, "district") is None, "None 安全")

    gear = next(e for e in mapping.ENTITIES if e["key"] == "gearState")
    for raw, expect in (("10", "P"), ("11", "R"), ("13", "D")):
        state, _ = mapping.to_state(gear, {"gearState": raw})
        check(state == expect, f"挡位 {raw} -> {expect}")


def main() -> int:
    test_signatures()
    test_mapping()
    test_token_normalize()
    test_trim_and_gear()
    print()
    if FAILS:
        print(f"FAILED ({len(FAILS)}): " + "; ".join(FAILS))
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
