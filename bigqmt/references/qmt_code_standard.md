# BigQMT 代码规范

## 1. 编码与文件头

- QMT脚本第一行必须为：`# coding: gbk`
- 策略模板文件必须保存为 `GBK` 编码。

## 2. 命名规范

- 常量：`UPPER_SNAKE_CASE`
- 变量/函数：`snake_case`
- 全局状态对象：`class G: pass` + `g = G()`

## 3. 结构规范

建议顺序：
1. 常量与策略参数
2. 全局状态对象
3. 工具函数（时间/日志/计算）
4. 数据访问函数
5. 统一下单封装函数
6. 生命周期函数（`init`、`after_init`、`handlebar`、`stop`）

## 4. 日志规范（个人风格）

统一格式：`[YYYY-MM-DD HH:MM:SS][LEVEL][STRATEGY][SYMBOL] message`

示例：
- `[2026-03-27 10:02:11][INFO][ma_cross][000001.SZ] signal=golden_cross vol=500`
- `[2026-03-27 10:02:12][WARN][ma_cross][000001.SZ] skip duplicate order remark=buy_123`

## 5. 风控最小集

- 账户状态检查
- 时段过滤
- 重复下单拦截
- 单次最大仓位/金额限制
- 连续触发冷却时间

## 6. 禁止项

- 在多个地方直接裸调 `passorder`
- 将策略核心状态混写到 `C` 自定义字段
- 把账号、标的、风险阈值散落硬编码在多个函数中
