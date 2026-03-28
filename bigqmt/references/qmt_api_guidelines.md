# BigQMT API 使用规范

## 1. 运行模式优先级

- 回测模式：优先使用 `get_market_data_ex(..., subscribe=False)` 读取本地历史数据。
- 实盘模式：按需使用 `subscribe_quote` / `subscribe_whole_quote` / `get_full_tick`。

## 2. 生命周期约定

- `init(C)`：仅做参数与状态初始化。
- `after_init(C)`：放置部分仅适合初始化后调用的接口。
- `handlebar(C)`：主信号处理入口。
- `stop(C)`：结束清理与统计输出。

## 3. 状态管理硬规则

- 不在 `C` 自定义字段保存跨bar可变状态。
- 必须使用全局状态对象管理：待确认委托、冷却时间、去重键、策略阶段状态。

## 4. 下单规则

- 所有 `passorder` 必须经统一下单封装函数调用。
- 每笔下单前，至少做以下检查：
  1. 账户登录与可用性
  2. 可用资金/可用持仓
  3. 交易时段
  4. 重复下单拦截（remark去重）
  5. 手数对齐（A股通常100股整数倍）

## 5. quicktrade 使用策略

- `quicktrade=0`：逐K线生效场景默认值。
- `quicktrade=2`：立即委托，仅在明确需要即时下单时启用。
- 使用 `quicktrade=2` 时必须有幂等与重复下单保护。

## 6. 建议优先API

- 行情：`get_market_data_ex`、`get_full_tick`
- 订阅：`subscribe_quote`、`unsubscribe_quote`、`subscribe_whole_quote`
- 交易：`passorder`、`get_trade_detail_data`
- 定时：`schedule_run`、`cancel_schedule_run`（优先），`run_time`（兼容旧代码）
