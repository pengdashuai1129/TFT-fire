# ADR 0002：KB 更新器归 Main，Core 只读 active 目录

- 状态：已接受
- 日期：2026-12-01

## 背景

KB 更新需要 HTTPS 下载、sha256 校验、原子切换文件和失败回滚。这些能力在 Electron Main 里更自然，且不必让 Python 侧接触网络与更新状态。

## 决策

- **Main**：检查 manifest、下载、校验、写 `userData/kb/staging`、原子切换 `active.json`、回滚。
- **Core**：只读取 `active` 指向的目录；更新完成后 Main 通过 IPC/事件通知 Core reload。
- 安装包内置基线 `apps/desktop/resources/kb-baseline/`；运行时始终以 `userData/kb` 为准。
- 应用更新（electron-updater）与 KB 更新两条通道互不依赖。

## 后果

- 更新逻辑只实现一次，避免 Main/Core 各写一遍。
- Core 的测试可以用固定目录，不需要网络。
- Main 崩溃时 Core 仍可使用上一版 active KB。
