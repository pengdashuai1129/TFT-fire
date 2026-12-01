# 规则 DSL（rules.json）

> 决策依据：见 [ADR 0001](adr/0001-rules-in-kb.md)。规则是 KB 数据，解释器是代码。

## 文件

- `rules.json`：规则表（KB 包内）
- `rules.schema.json`：JSON Schema，发布前校验
- 示例：[apps/desktop/resources/kb-baseline/rules.json](../apps/desktop/resources/kb-baseline/rules.json)

## 顶层结构

```json
{
  "schemaVersion": 1,
  "setNumber": 19,
  "patch": "19.1",
  "rules": []
}
```

## 条件

只允许白名单字段与操作符，**不做任意表达式求值**。

| 字段 | 类型 | 说明 |
|---|---|---|
| `stage.phase` | int | 阶段数字（1..7） |
| `stage.round` | int | 小回合数字 |
| `gold` | int | 金币 |
| `level` | int | 等级 |
| `hp` | int | 血量 |
| `streak` | int | 连胜/连败（正/负；未知时不满足） |
| `comp.slug` | string | 用户选定/推荐的阵容 |
| `augment.count` | int | 已选海克斯数量 |
| `item.component.count` | int | 散件数量 |

操作符：`eq` `ne` `gt` `gte` `lt` `lte` `in` `not_in` `contains` `exists`。

组合：`all` / `any` / `not`，最大嵌套 3 层。

```json
{ "all": [
  { "field": "stage.phase", "op": "lt", "value": 4 },
  { "field": "gold", "op": "gte", "value": 50 }
] }
```

## 动作

```json
{
  "kind": "economy",
  "title": "存钱，不 D 牌",
  "reason": "4-1 前保持 50 金吃满利息，血量安全。",
  "priority": 60,
  "confidence": 0.8,
  "requiresComp": false
}
```

- `kind`：`augment` / `item` / `economy` / `comp` / `generic`
- `priority`：0–100，降序取前 3
- `confidence`：0–1，低于阈值时 UI 标注"低置信"
- `requiresComp`：true 时，未选阵容则跳过

## 求值规则

1. 字段缺失 → 该条件不满足（`exists` 除外）。
2. 未知字段/操作符 → 校验阶段拒绝，不进入运行时。
3. 同一 `id` 重复 → 校验失败。
4. 输出按 `priority` 降序、`id` 升序稳定排序，最多 3 条。
5. 同一输入 + 同一规则表 + 同一字段值必须得到同一输出（回放测试的基准）。

## 版本与回滚

- `schemaVersion` 变更才需要发 App；规则内容变更走 KB。
- KB manifest 带 `rulesVersion` / `setNumber` / `patch`。
- 规则出错时把 manifest 指回上一版即可回滚。
