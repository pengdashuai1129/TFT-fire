# ADR 0001：规则表放在 KB，解释器放在代码

- 状态：已接受
- 日期：2026-12-01

## 背景

补丁会改变海克斯、装备、阵容的优先级。如果规则写在代码里，每个补丁都要发 App；如果规则完全由 LLM 生成，则不可复现、不可回滚。

## 决策

- 规则表是 KB 数据：`rules.json`，用 `rules.schema.json` 校验。
- 解释器是代码：Core 的 `DecisionService` 只实现白名单 DSL 求值。
- DSL 条件只允许 `field / op / value` 与 `all / any / not`，**不做任意表达式求值**。
- 规则带稳定 `id`、`priority`、`confidence`；按优先级取前 3 条。
- 规则变更走 KB 更新通道；解释器/字段变更才发 App。

## 后果

- 补丁当天可以只发 KB。
- 需要 DSL 文档、schema、回放测试（同一 state 必须得到同一建议）。
- 新增字段要先加进字段白名单，再改解释器。
