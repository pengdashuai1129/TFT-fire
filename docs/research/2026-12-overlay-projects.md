# 参考项目调研（2026-12）

> 只看架构与交互，不复制代码。许可证以仓库标注为准。

| 项目 | 技术栈 | 定位 | 借鉴点 | 许可证 |
|---|---|---|---|---|
| [TFT-Hextech-Helper](https://github.com/WJZ-P/TFT-Hextech-Helper) | Electron + React + TS + electron-vite；OpenCV.js + Tesseract.js；识别在主进程 | 最接近的 TFT 视觉识别项目 | 状态机（Idle→Start→Lobby→Loading→InGame→End）、`SeasonRegistry`、按赛季生成模板/数据的脚本、GPU 兜底、原生模块预检、崩溃日志先行 | CC BY-NC-ND（仅参考） |
| [LeagueAkari](https://github.com/LeagueAkari/LeagueAkari) | Electron + Vue3 + TS；MobX + TypeORM/SQLite；Shard DI；多渲染窗口 | 成熟的客户端工具工程化样板 | DI + 生命周期、模块分组、多窗口独立入口、主↔渲染状态镜像、`config-migrate`、`self-update` | MIT |
| [Firestone](https://github.com/Zero-to-Heroes/firestone) | NX monorepo + Angular；从 Overwolf 迁到独立 Electron | 设计文档的参照对象 | monorepo 拆 shared libs、主窗/悬浮窗/后台窗分离、悬浮窗独立缓存、hotkeys | 无许可证（仅参考） |
| [Hearthstone Deck Tracker](https://github.com/HearthSim/Hearthstone-Deck-Tracker) | C# WPF；`HearthWatcher` 独立项目 + 测试 | 传统记牌器标杆 | 采集层与 UI 分离、一份 tracked state 供多窗口、插件机制、采集层独立测试 | 无许可证（仅参考） |
| [tft-advisor](https://github.com/ndh0408/tft-advisor) | Node/JS Overwolf app；纯 JS 决策引擎 + `playbook.json` | 只读、只建议，目标几乎一致 | 每补丁构建一次 playbook、引擎与 UI 分离、`GEP → GameState → decide()` | MIT |
| [tft-synapse](https://github.com/Mattbusel/tft-synapse) | Rust；2999 优先，失败回退屏幕像素 | 提供 2999 字段可用性实测 | 数据源探测与降级、状态栏显示数据源、点击穿透/透明度设置 | 见仓库 |

结论与"不借鉴"清单见 [架构.md §12](../架构.md)。
