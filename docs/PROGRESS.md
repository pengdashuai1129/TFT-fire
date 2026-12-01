# TFT-fire 进度表

> 快照：2026-12-01 15:40 ｜ HEAD `7113ba3` ｜ 任务分解见 [ROADMAP.md](ROADMAP.md)，验收口径以 [设计.md](设计.md) / [架构.md](架构.md) 为准
>
> 本表只记**现状与证据**，不记计划；计划在 ROADMAP。每次收工改一张表 + 加一行变更记录。

## 一句话状态

M0 的代码与打包已完整（NSIS 安装包 130.5MB 可产出），但**安装冒烟从未执行**；识别管线（M1）为 0。当前瓶颈不是写代码，是**采集方案未定**。

## 领域状态

| 领域 | 状态 | 证据 | 缺口 / 下一步 |
|---|---|---|---|
| 桌面壳 | 🟢 85% | `src/main` 13 个模块：单实例、窗口、托盘、zod 配置（schemaVersion）、electron-log、preflight、crash handler、IPC | 全局快捷键未接；overlay 固定主屏（多显示器/DPI 未处理）；settings/debug 窗口未建；IPC 无 sender 校验 |
| 后端分层 | 🟡 55% | `api/{routes,ws,schemas}`、`application`、`domain`、`ports`、`infrastructure`、`bootstrap` 齐全；7 个 schema | 只有 State/Frame 两个用例；无 OCR / DB / KB；domain 只有 `MatchState`、`Observed` |
| 契约生成链 | 🟢 90% | pydantic → 7 个 JSON Schema → `generated.ts`；`protocol:gen` 幂等；`protocol:check` 进 CI | WS `payload` 仍是 `dict[str, Any]`，未按事件拆类型 |
| 采集 | 🔴 10% | `capture.ts` 单帧预览，优先匹配游戏窗口 | 无循环、无 JPEG、无 `POST /v1/frames`、无 burst |
| 识别 | ⚪ 0% | — | OCR（RapidOCR）、模板匹配、ROI 全无 |
| 数据源与仲裁 | 🔴 10% | `ports/data_source.py`（probe/read/healthy/cooldown/priority）+ `Observed` | 无 LCU/2999 适配器，无仲裁器 |
| 规则引擎 | 🔴 15% | `rules-dsl.md` + 基线 `rules.json` + schema 校验测试 | 无解释器；无 `group`/冷却；无回放用例 |
| KB | 🟡 25% | manifest 设计 + `resources/kb-baseline/` + 打包挂载；**WIP（未提交）**：`src/tft_fire/kb/` 的 datatft 归一化 + pydantic 模型 | 爬虫、`build_kb`、更新器、Core 加载器；WIP 尚未接测试 |
| 持久化 | ⚪ 0% | 表结构已设计（match / suggestion / feedback …） | 无 SQLAlchemy / Alembic / 落库 |
| 打包发布 | 🟢 70% | `dist/app/TFT-fire-0.1.0-setup.exe`（130.5MB）、sidecar onedir、extraResources 含 kb-baseline | 未冒烟；无签名；无 electron-updater |
| CI / 质量 | 🟢 85% | 11 步：version / protocol / typecheck / lint / format / build / ruff / mypy / pytest | 无 E2E、无回放集、无覆盖率 |
| 文档 | 🟢 90% | 设计 / 架构 / ROADMAP / RULES-DSL / 4 篇 ADR / measurements / research | 6 条待修（见末尾） |

## 里程碑

| 里程碑 | 验收条件 | 状态 | 说明 |
|---|---|---|---|
| M0 骨架 + 安装包 | 干净 Win10/11 装完即可运行，看到自己截的一帧 | ⚠️ 代码完成，未冒烟 | 安装包已产出，缺一次干净环境验证 |
| M1 认数字 | 50 帧数字准确率 ≥98% | ⬜ 0% | 依赖 A1–A5 |
| M1.5 知识库 | 改版本号能自动更新；断网用内置基线；规则回放通过 | ⬜ 5% | 只有设计与基线骨架 |
| M2 海克斯/装备/经济 | 10 次识别名字全对；P95 < 300ms | ⬜ 0% | 依赖 C/D 阶段 |
| M3 场面（可选） | 槽位识别达标 | ⏸ 不做 | 保持后置 |
| M4 复盘 | 打完 10 局能看到统计 | ⬜ 0% | 依赖持久化 |
| M5 分发 | 用户下载安装即用 | ⬜ 10% | 只有 CI + NSIS |

**粗算**：M0 ≈ 90%，其余合计 ≈ 5%。在 A1/A2 打通前，改识别、改规则都不会提升整体进度。

## 下一步（按顺序，不要并行）

| 步骤 | 内容 | 时间盒 | 验收 |
|---|---|---|---|
| **S0 冒烟** | 装 130MB 包，验证 sidecar 拉起 / 握手 / 截一帧 / 托盘 / 退出清理 / kb-baseline 在 `resources/` | 0.5 天 | 干净用户配置下全过；问题记进本表 |
| **S1 = A1** | 采集方案 spike：Electron `getUserMedia` vs Python `dxcam`，产出 ADR 0005 | 1 天 | 1080p 5fps/60s、黑帧 0、单帧 P95 <30ms、CPU <10%、无边框全屏+窗口化都测 |
| **S2 = A2** | 采集循环：2–3fps、队列深度 1、JPEG q70、`POST /v1/frames`、burst | 1–2 天 | 60s 无积压；P95 抓帧+编码 <30ms；sidecar 内存稳定 |

S1 若选 dxcam，**帧在 Core 内产生**，会改动架构 §2「帧只走 Main → Core」的边界，必须在 ADR 0005 里写明并由架构文档同步。

## 变更记录

| 日期 | 变更 |
|---|---|
| 2026-12-01 | 初版：M0 代码与打包完成，识别 0；下一步 S0 冒烟 → A1 → A2 |

## 文档待办（6 条，未改）

1. `rules-dsl.md` 缺规则互斥（`group`）与冷却（`cooldownSeconds`），`contains` 的 `value` 类型未约束。
2. 架构 §2.1 `board` 行写「用户点选（MVP）」又写「不做整盘识别」，自相矛盾。
3. 架构 §3 目录树仍是目标态（`preflight/`、`renderer/overlay/` 等不存在），缺 `(规划)` 标注。
4. 设计 §8「坐标标定」仍是旧文案，与架构 §2.3 的「归一化 + 锚点 + 五元组」不一致。
5. 设计 §6 M2 验收「建议延迟 < 1s」与架构 §2.2「P95 185ms」差一个数量级。
6. `check-versions.mjs` 未覆盖 `config.py` 的 `SERVICE_VERSION`；`kb-baseline/README.md` 未写基线过期策略。

（「rules 无校验门禁」一条已由 `tests/test_rules_schema.py` 覆盖，属已解决，不在上表。）
