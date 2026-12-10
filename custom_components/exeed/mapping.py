"""Field -> entity mapping. Pure Python (no Home Assistant imports) so it can be
unit-tested offline against captured payloads."""

from __future__ import annotations

import re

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
    dict(key="gearState", name="挡位", kind="sensor", group=2, confirmed=True,
         options={"10": "P", "11": "R", "13": "D"},
         extra="10=P 11=R 13=D（实测确认）；其它值原样保留"),
    dict(key="speedCar", name="车速", kind="sensor", group=2, unit="km/h",
         device_class="speed", state_class="measurement", confirmed=True),
    dict(key="bmsState", name="电池状态", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="chargingGun", name="充电枪", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="chargingCoverState", name="充电口", kind="binary", group=2, on_values=["1"], confirmed=True),
    dict(key="airState", name="空调", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="engineState", name="发动机", kind="binary", group=2, on_values=["1"], confirmed=False),
    dict(key="online", name="在线", kind="binary", group=2, on_values=["1"], confirmed=True),
    dict(key="carAntiTheftState", name="防盗状态", kind="sensor", group=2, confirmed=False, options={}),
    dict(key="hood", name="前机舱盖", kind="binary", group=2, on_values=["1"], confirmed=True),
    dict(key="sunshadeOpening", name="遮阳帘开度", kind="sensor", group=2, unit="%",
         state_class="measurement", confirmed=False),
    dict(key="remainingCharge", name="剩余充电时长", kind="sensor", group=2, confirmed=True, fmt="duration",
         extra="云端以分钟为单位；充电完成后会残留几分钟，这里按「已充满/未在充电」处理"),

    # ---------------- 第三批 ----------------
    dict(key="lat", name="纬度", kind="sensor", group=3, confirmed=True),
    dict(key="lon", name="经度", kind="sensor", group=3, confirmed=True),
    dict(key="averageElectricity", name="平均电耗", kind="sensor", group=3, unit="kWh/100km",
         state_class="measurement", confirmed=True),
    dict(key="averageFuel", name="平均油耗", kind="sensor", group=3, unit="L/100km",
         state_class="measurement", confirmed=True),
    dict(key="totalVoltage", name="总电压", kind="sensor", group=3, unit="V",
         device_class="voltage", state_class="measurement", confirmed=False),
    dict(key="totalCurrent", name="总电流", kind="sensor", group=3, unit="A",
         device_class="current", state_class="measurement", confirmed=False),
    dict(key="lAreaTemp", name="主驾设定温度", kind="sensor", group=3, unit="°C",
         device_class="temperature", state_class="measurement", confirmed=False),
    # ---------------- 第四批：高级/内部字段（默认禁用，需在实体页面手动启用） ----------------
    dict(key="acCurrent", name="交流充电电流", kind="sensor", group=4, confirmed=True, unit="A", device_class="current", state_class="measurement"),
    dict(key="acPower", name="慢充功率", kind="sensor", group=4, confirmed=True, compute="ac_power", unit="kW", device_class="power", state_class="measurement",
         extra="由 交流充电电流 × 交流充电电压 ÷ 1000 计算"),
    dict(key="acVoltage", name="交流充电电压", kind="sensor", group=4, confirmed=True, unit="V", device_class="voltage", state_class="measurement"),
    dict(key="afterAddOilAverageEnergy", name="加油后平均能耗", kind="sensor", group=4, confirmed=True, unit="L/100km", state_class="measurement"),
    dict(key="afterAddOilAverageSpeed", name="加油后平均车速", kind="sensor", group=4, confirmed=True, unit="km/h", device_class="speed", state_class="measurement"),
    dict(key="afterAddOilMileage", name="加油后行驶里程", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="afterChargingAverageEnergy", name="充电后平均电耗", kind="sensor", group=4, confirmed=True, unit="kWh/100km", state_class="measurement"),
    dict(key="afterChargingAverageSpeed", name="充电后平均车速", kind="sensor", group=4, confirmed=True, unit="km/h", device_class="speed", state_class="measurement"),
    dict(key="afterChargingMileage", name="充电后行驶里程", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="afterEnergyLowVoltageRate", name="能量分配·低压", kind="sensor", group=4, confirmed=True, unit="%", state_class="measurement"),
    dict(key="afterEnergyOtherRate", name="能量分配·其他", kind="sensor", group=4, confirmed=True, unit="%", state_class="measurement"),
    dict(key="afterEnergyThermalRate", name="能量分配·空调", kind="sensor", group=4, confirmed=True, unit="%", state_class="measurement"),
    dict(key="afterEnergyTravelRate", name="能量分配·行驶", kind="sensor", group=4, confirmed=True, unit="%", state_class="measurement"),
    dict(key="airPur", name="空气净化", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "4": "开启/自动"}),
    dict(key="averageElectricityNew", name="平均电耗(原始精度)", kind="sensor", group=4, confirmed=False, unit="kWh/100km", state_class="measurement"),
    dict(key="averageFuelRev", name="平均油耗(增程)", kind="sensor", group=4, confirmed=False, unit="L/100km", state_class="measurement"),
    dict(key="averageFuelRevNew", name="平均油耗(增程,原始精度)", kind="sensor", group=4, confirmed=False, unit="L/100km", state_class="measurement"),
    dict(key="avgEnergyLoss", name="平均能量损耗", kind="sensor", group=4, confirmed=False, unit="kWh/100km", state_class="measurement"),
    dict(key="batteryPackInsulation", name="电池包绝缘电阻", kind="sensor", group=4, confirmed=False),
    dict(key="carExecuteTime", name="指令执行时间", kind="sensor", group=4, confirmed=False, device_class="timestamp"),
    dict(key="carReadyId", name="车辆就绪ID", kind="sensor", group=4, confirmed=False),
    dict(key="carReadyStatus", name="车辆就绪状态", kind="sensor", group=4, confirmed=False, options={"0": "未就绪", "1": "就绪"}),
    dict(key="carSpoilerState", name="尾翼状态", kind="sensor", group=4, confirmed=False, options={"0": "收起", "4": "展开"}),
    dict(key="chargingGunDc", name="直流充电枪", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="chargingStationCurrent", name="充电桩电流", kind="sensor", group=4, confirmed=False, unit="A", device_class="current", state_class="measurement"),
    dict(key="chargingStationVoltage", name="充电桩电压", kind="sensor", group=4, confirmed=False, unit="V", device_class="voltage", state_class="measurement"),
    dict(key="comprehensiveMileage", name="综合续航", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement"),
    dict(key="comprehensiveMileageCltc", name="综合续航·CLTC", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement"),
    dict(key="comprehensiveMileageWltc", name="综合续航·WLTC", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement"),
    dict(key="conditionTypeFlag", name="车况类型标记", kind="sensor", group=4, confirmed=False),
    dict(key="dSeatHeatingState", name="主驾座椅加热", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="dSeatVentilateState", name="主驾座椅通风", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="electricityCall", name="电量提醒标记", kind="sensor", group=4, confirmed=False),
    dict(key="electricitymileage", name="纯电续航(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="electricitymileageCltc", name="纯电续航·CLTC(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="electricitymileageWltc", name="纯电续航·WLTC(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="fWinHeatingState", name="前风挡加热", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="frontTrunkState", name="前备箱", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="fuelMileage", name="燃油续航(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="fuelMileageCltc", name="燃油续航·CLTC(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="fuelMileageWltc", name="燃油续航·WLTC(旧口径)", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="measurement", disabled=True),
    dict(key="gloveBoxState", name="手套箱", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="hVoltageState", name="高压系统状态", kind="sensor", group=4, confirmed=False, options={"0": "断开", "1": "接通"}),
    dict(key="lFrontTyre", name="左前胎压(bar)", kind="sensor", group=4, confirmed=True, unit="bar", device_class="pressure", state_class="measurement"),
    dict(key="lFrontTyreCall", name="左前胎压告警标记", kind="sensor", group=4, confirmed=False),
    dict(key="lFrontTyreTemp", name="左前胎温", kind="sensor", group=4, confirmed=True, unit="°C", device_class="temperature", state_class="measurement"),
    dict(key="lRearTyre", name="左后胎压(bar)", kind="sensor", group=4, confirmed=True, unit="bar", device_class="pressure", state_class="measurement"),
    dict(key="lRearTyreCall", name="左后胎压告警标记", kind="sensor", group=4, confirmed=False),
    dict(key="lRearTyreTemp", name="左后胎温", kind="sensor", group=4, confirmed=True, unit="°C", device_class="temperature", state_class="measurement"),
    dict(key="lSeatHeatingState2", name="左后座椅加热", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="lSeatVentilateState2", name="左后座椅通风", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="liftgateOperateState", name="尾门动作状态", kind="sensor", group=4, confirmed=False, options={"0": "停止", "2": "动作中"}),
    dict(key="mSeatHeatingState2", name="中排座椅加热", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启", "255": "无效"}),
    dict(key="mSeatVentilateState2", name="中排座椅通风", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启", "255": "无效"}),
    dict(key="oilOdometer", name="燃油里程", kind="sensor", group=4, confirmed=False, unit="km", device_class="distance", state_class="total_increasing"),
    dict(key="pSeatHeatingState", name="副驾座椅加热", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="pSeatVentilateState", name="副驾座椅通风", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="powerOnCountingStatus", name="上电计时状态", kind="sensor", group=4, confirmed=False),
    dict(key="rFrontTyre", name="右前胎压(bar)", kind="sensor", group=4, confirmed=True, unit="bar", device_class="pressure", state_class="measurement"),
    dict(key="rFrontTyreCall", name="右前胎压告警标记", kind="sensor", group=4, confirmed=False),
    dict(key="rFrontTyreTemp", name="右前胎温", kind="sensor", group=4, confirmed=True, unit="°C", device_class="temperature", state_class="measurement"),
    dict(key="rRearTyre", name="右后胎压(bar)", kind="sensor", group=4, confirmed=True, unit="bar", device_class="pressure", state_class="measurement"),
    dict(key="rRearTyreCall", name="右后胎压告警标记", kind="sensor", group=4, confirmed=False),
    dict(key="rRearTyreTemp", name="右后胎温", kind="sensor", group=4, confirmed=True, unit="°C", device_class="temperature", state_class="measurement"),
    dict(key="rSeatHeatingState2", name="右后座椅加热", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="rSeatVentilateState2", name="右后座椅通风", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "2": "开启"}),
    dict(key="rWinHeatingState", name="后风挡加热", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="rearviewMirrorHeatingState", name="后视镜加热", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="sentinelMode", name="哨兵模式", kind="sensor", group=4, confirmed=False, options={"0": "关闭", "1": "开启", "255": "无效"}),
    dict(key="steerWheelHeatLevel", name="方向盘加热档位", kind="sensor", group=4, confirmed=False),
    dict(key="steeringWheelState", name="方向盘加热", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="sunshadeMoveState", name="遮阳帘动作状态", kind="sensor", group=4, confirmed=False, options={"0": "停止", "6": "动作中"}),
    dict(key="time", name="车辆最后上报时间", kind="sensor", group=4, confirmed=True, device_class="timestamp"),
    dict(key="trunkLock", name="后备箱锁", kind="binary", group=4, confirmed=False, on_values=["1"]),
    dict(key="vcuElectricitymileageCltc", name="纯电续航·CLTC", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="vcuElectricitymileageWltc", name="纯电续航·WLTC", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="vcuFuelMileageCltc", name="燃油续航·CLTC", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="vcuFuelMileageWltc", name="燃油续航·WLTC", kind="sensor", group=4, confirmed=True, unit="km", device_class="distance", state_class="measurement"),
    dict(key="vin", name="车架号", kind="sensor", group=4, confirmed=True),

]

FIELD_COUNT = 119

# 哨兵值（无数据）——直接当作未知，避免把 65535 km 显示成实体状态
INVALID_VALUES = {"65535", "65535.0", "65535.00"}


def value_of(payload: dict, key: str):
    """Return the raw string value for key, or None."""
    v = payload.get(key)
    if v is None or v == "":
        return None
    return v


def _to_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _format_minutes(minutes: float) -> str:
    """分钟数 -> 「x小时y分」，不足 1 小时只显示「y分」。"""
    total = int(round(minutes))
    hours, mins = divmod(max(total, 0), 60)
    if hours and mins:
        return f"{hours}小时{mins}分"
    if hours:
        return f"{hours}小时"
    return f"{mins}分"


def _compute(kind: str, payload: dict):
    """派生实体：不直接对应某个云端字段。"""
    if kind == "ac_power":
        current = _to_float(value_of(payload, "acCurrent"))
        voltage = _to_float(value_of(payload, "acVoltage"))
        if current is None or voltage is None:
            return None
        if current <= 0 or voltage <= 0:
            return 0
        return round(current * voltage / 1000, 2)
    return None


def to_state(entity: dict, payload: dict):
    """Convert a raw field into (state, attributes) without HA deps."""
    raw = value_of(payload, entity["key"])
    attrs = {
        "source_field": entity["key"],
        "semantics_confirmed": bool(entity.get("confirmed", True)),
    }
    if raw is not None:
        attrs["raw_value"] = raw
    if raw in INVALID_VALUES:
        return None, attrs
    if entity["kind"] == "binary":
        if raw is None:
            return None, attrs
        return ("on" if raw in entity.get("on_values", []) else "off"), attrs

    compute = entity.get("compute")
    if compute:
        state = _compute(compute, payload)
        attrs["computed"] = True
        return state, attrs

    if raw is None:
        return None, attrs

    if entity.get("fmt") == "duration":
        minutes = _to_float(raw)
        if minutes is None:
            return None, attrs
        attrs["minutes"] = minutes
        attrs["human"] = _format_minutes(minutes)
        if minutes <= 5:
            charging = str(payload.get("chargingGun", "")) == "1" or \
                str(payload.get("chargingFlag", "")) in ("1", "2")
            return ("已充满" if charging else "未在充电"), attrs
        return _format_minutes(minutes), attrs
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


_PROVINCE_RE = re.compile(
    r"^(?:中国\s*)?(?:[\u4e00-\u9fa5]{2,8}?(?:省|自治区|特别行政区))"
)


def strip_province(address: str | None) -> str | None:
    """去掉地址开头的省级前缀，让地址从「xx市」开始。

    只处理「xx省 / xx自治区 / xx特别行政区」，直辖市（北京市等）与
    无法识别的格式原样返回。
    """
    if not address:
        return address
    text = str(address).strip()
    if not text:
        return text
    stripped = _PROVINCE_RE.sub("", text).strip()
    return stripped or text


