---
name: bigqmt
description: Use when编写、重构或审查QMT量化策略代码，且需要严格遵循内置QMT Python API约束（如passorder/get_market_data_ex/get_trade_detail_data/subscribe_quote/run_time/schedule_run）、统一代码风格、风控规则与状态管理方式。
---

# BigQMT

## 概述

用于在 QMT 环境下稳定地编写策略：统一接口调用方式、统一日志与命名规范、统一下单风控护栏，避免实盘常见错误。

## 工作流

1. 先明确运行模式：回测或实盘。
2. 选择触发机制：`handlebar`、`subscribe_quote`、`run_time/schedule_run`。
3. 选择数据API：
   - 回测优先 `get_market_data_ex(..., subscribe=False)`。
   - 实盘按需使用 `subscribe_quote` / `subscribe_whole_quote` / `get_full_tick`。
4. 所有下单统一走封装函数，不允许散落调用 `passorder`。
5. 下单前必须执行风控护栏：账户可用性、可用资金/持仓、去重、交易时段、手数对齐。
6. 可变状态放在全局状态对象，不放到 `ContextInfo` 自定义字段。
7. 先 dry-run 日志验证，再放开实盘下单。

## 强制规范

- QMT 策略脚本第一行必须是 `# coding: gbk`。
- 保留生命周期函数：`init`、`handlebar`，按需使用 `after_init`、`stop`。
- 不依赖 `ContextInfo` 自定义字段做跨bar持久化。
- `quicktrade=2` 仅在明确需要“立即委托”时使用，并配套幂等控制。
- 每笔委托日志至少包含：时间、方向、标的、数量、原因、唯一remark。

## 参考文件

- `references/qmt_api_guidelines.md`
- `references/qmt_code_standard.md`
- `references/api_index.md`
- `scripts/strategy_template.py`

## 交付检查

- 回测/实盘分支逻辑清晰。
- 常量集中定义，无散落魔法值。
- 统一下单封装已启用。
- 全局状态对象初始化一次且字段清晰。
- 日志可复盘信号与委托路径。
