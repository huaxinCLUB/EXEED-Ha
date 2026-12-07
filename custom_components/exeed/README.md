# 星途 EXEED · Home Assistant 只读车况集成

这是 Home Assistant 自定义集成 `exeed` 的组件目录。

- 完整文档、安装步骤、实体清单、协议说明见仓库根目录 [README](../../README.md)
- 协议与签名细节见 [docs/PROTOCOL.md](../../docs/PROTOCOL.md)
- 本组件**只读**，不含任何控车指令
- 语义未证实的实体名带 `(待确认)`，原始值在 `raw_value` 属性

```
custom_components/exeed/
├── __init__.py        # 入口、设备信息、平台转发
├── api.py             # 两套签名、token 刷新、车况请求
├── auth.py            # token 台账、保活、过期预警
├── config_flow.py     # 配置 / 选项 / reauth
├── const.py           # 端点与 App 级常量
├── coordinator.py     # DataUpdateCoordinator
├── mapping.py         # 119 字段 → 119 实体（41 默认启用 / 78 高级默认禁用）
├── entity.py          # 实体基类
├── sensor.py
├── binary_sensor.py
├── device_tracker.py
└── diagnostics.py     # 脱敏诊断
```
