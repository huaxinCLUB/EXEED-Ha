"""Field -> entity mapping. Pure Python (no Home Assistant imports) so it can be
unit-tested offline against captured payloads."""

from __future__ import annotations

# group: 1 = 第一批 2 = 第二批 3 = 第三批
# kind: sensor | binary
# confirmed=False 表示语义尚未用真实场景验证，实体名会带 (待确认)
ENTITIES: list[dict] = [
    # ---------------- 第一批 ----------------
    dict(key="electricitySurplus", name="剩余电量", kind="sensor", group=1,
         unit="%", device_class="battery", state_class="measurement", confirmed=True),
    dict(key="oilSurplus", name="剩余油量", kind="sensor", group=1,
         unit="%", state_class="measurement", confirmed=True),
    dict(key="odometer", name="总里程", kind="sensor", group=1,
         unit="km", device_class="distance", state_class="total_increasing", confirmed=True),
    dict(key="vcuElectricitymileage", name="纯电续航", kind="sensor", group=1,
         unit="km", device_class="distance", state_class="measurement", confirmed=True),
    dict(key="vcuFuelMileage", name="燃油续航", kind="sensor", group=1,
         unit="km", device_class="distance", state_class="measurement", confirmed=True),
    dict(key="inCarTemperature", name="车内温度", kind="sensor", group=1,
         unit="°C", device_class="temperature", state_class="measurement", confirmed=True),
    dict(key="leftFrontTyrekPa", name="左前胎压", kind="sensor", group=1,
         unit="kPa", device_class="pressure", state_class="measurement", confirmed=True),
    dict(key="rightFrontTyrekPa", name="右前胎压", kind="sensor", group=1,
         unit="kPa", device_class="pressure", state_class="measurement", confirmed=True),
    dict(key="leftRearTyrekPa", name="左后胎压", kind="sensor", group=1,
         unit="kPa", device_class="pressure", state_class="measurement", confirmed=True),
    dict(key="rightRearTyrekPa", name="右后胎压", kind="sensor", group=1,
         unit="kPa", device_class="pressure", state_class="measurement", confirmed=True),
    dict(key="chargingFlag", name="充电状态", kind="sensor", group=1, confirmed=False,
         options={},        # 枚举未证实，保留原始值
         extra="原始枚举值，语义待确认"),
    dict(key="doorLock", name="车锁", kind="binary", group=1, confirmed=False,
         on_values=["1"], extra="0=锁止 1=解锁 为推测，待确认"),
    dict(key="frontLeftDoor", name="左前门", kind="binary", group=1,
         on_values=["1"], confirmed=True),
    dict(key="frontRightDoor", name="右前门", kind="binary", group=1,
         on_values=["1"], confirmed=True),
    dict(key="backLeftDoor", name="左后门", kind="binary", group=1,
         on_values=["1"], confirmed=True),
    dict(key="backRightDoor", name="右后门", kind="binary", group=1,
         on_values=["1"], confirmed=True),
    dict(key="trunkDoor", name="后备箱", kind="binary", group=1,
         on_values=["1"], confirmed=True),
    dict(key="systemDatetime", name="车辆数据时间", kind="sensor", group=1,
         device_class="timestamp", confirmed=True),

    # ---------------- 第二批 ----------------
    dict(key="frontLeftWindowState", name="左前车窗", kind="sensor", group=2, confirmed=False,
         options={"0": "关闭", "1": "打开", "2": "关闭"}, extra="2 的含义待确认"),
    dict(key="frontRightWindowState", name="右前车窗", kind="sensor", group=2, confirmed=False,
         options={"0": "关闭", "1": "打开", "2": "关闭"}),
    dict(key="backLeftWindowState", name="左后车窗", kind="sensor", group=2, confirmed=False,
         options={"0": "关闭", "1": "打开", "2": "关闭"}),
    dict(key="backRightWindowState", name="右后车窗", kind="sensor", group=2, confirmed=False,
         options={"0": "关闭", "1": "打开", "2": "关闭"}),
    dict(key="gearState", name="挡位", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="speedCar", name="车速", kind="sensor", group=2, unit="km/h",
         device_class="speed", state_class="measurement", confirmed=True),
    dict(key="bmsState", name="电池状态", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="chargingGun", name="充电枪", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="chargingCoverState", name="充电口", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="airState", name="空调", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="engineState", name="发动机", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="online", name="在线", kind="binary", group=2, on_values=["1"], confirmed=True),
    dict(key="carAntiTheftState", name="防盗状态", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="hood", name="前机舱盖", kind="binary", group=2, on_values=["1"], confirmed=True),
    dict(key="sunshadeOpening", name="遮阳帘开度", kind="sensor", group=2, unit="%",
         state_class="measurement", confirmed=False),
    dict(key="remainingCharge", name="剩余充电时长", kind="sensor", group=2, confirmed=False),

    # ---------------- 第三批 ----------------
    dict(key="lat", name="纬度", kind="sensor", group=3, confirmed=True),
    dict(key="lon", name="经度", kind="sensor", group=3, confirmed=True),
    dict(key="averageElectricity", name="平均电耗", kind="sensor", group=3, unit="kWh/100km",
         state_class="measurement", confirmed=False),
    dict(key="averageFuel", name="平均油耗", kind="sensor", group=3, unit="L/100km",
         state_class="measurement", confirmed=False),
    dict(key="totalVoltage", name="总电压", kind="sensor", group=3, unit="V",
         device_class="voltage", state_class="measurement", confirmed=False),
    dict(key="totalCurrent", name="总电流", kind="sensor", group=3, unit="A",
         device_class="current", state_class="measurement", confirmed=False),
    dict(key="lAreaTemp", name="主驾设定温度", kind="sensor", group=3, unit="°C",
         device_class="temperature", state_class="measurement", confirmed=False),
]

FIELD_COUNT = 119


def value_of(payload: dict, key: str):
    """Return the raw string value for key, or None."""
    v = payload.get(key)
    if v is None or v == "":
        return None
    return v


def to_state(entity: dict, payload: dict):
    """Convert a raw field into (state, attributes) without HA deps."""
    raw = value_of(payload, entity["key"])
    attrs = {
        "source_field": entity["key"],
        "semantics_confirmed": bool(entity.get("confirmed", True)),
    }
    if raw is not None:
        attrs["raw_value"] = raw
    if entity["kind"] == "binary":
        if raw is None:
            return None, attrs
        return ("on" if raw in entity.get("on_values", []) else "off"), attrs
    if raw is None:
        return None, attrs
    opts = entity.get("options") or {}
    if opts:
        return opts.get(raw, raw), attrs
    # numeric?
    try:
        num = float(raw)
        if num == int(num):
            num = int(num)
        return num, attrs
    except (TypeError, ValueError):
        return raw, attrs
