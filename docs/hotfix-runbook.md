# 热补更新流程（KB）

**目标**：源站数据变化后，客户端在 **60 分钟内**自动看到新 KB；手动检查即时可见。

## 版本规则

- `kbVersion = YYYYMMDDHHMM`（UTC，分钟）。每次构建必须递增，**热补可以在同一天产生多个版本**。
- manifest 同时带 `gamePatch`、`dataUpdatedAt`、`publishedAt`：
  - `dataUpdatedAt` 取源数据的最后更新时间（datatft `databaseUpdateTime` / tftable `metadata.timestamp`）。
  - `publishedAt` 是构建/发布时间。
- 版本号不可复用；回滚通过把 manifest 指回旧版本，而不是删版本。

## 发布侧

```bash
# 1. 抓取（建议 cron 每 30 分钟；热补后手动执行）
npm run crawl:datatft
npm run crawl:tftable
npm run crawl:tftactics
npm run crawl:tierlist

# 2. 构建（kbVersion 精确到分钟）
npm run build:kb

# 3. 上传
#    a. 先上传不可变目录 dist/kb/<kbVersion>/
#    b. 最后原子替换 dist/kb/manifest.json
# 4. 验证：新 manifest 的 files sha256 与对象存储一致；客户端手动检查能看到新 kbVersion
```

## 客户端（已实现）

- 启动时异步检查，不阻塞界面。
- 运行中每 **30–60 分钟**检查一次（配置 `kb.checkIntervalMinutes`）。
- 设置页提供手动“检查更新”（主窗口 KB 卡片）。
- 下载校验、原子切换、Core 热加载、失败保留旧版/回滚。
- **待实现**：对局结束后触发、检测到 patch 变化强制检查（依赖会话/版本探测）。

## 回滚

- 发布失败：manifest 不动，客户端继续用旧版。
- 数据错误：把 manifest 指回上一版；客户端下次检查自动回滚。
- 每版记录 `kbVersion / gamePatch / dataUpdatedAt / 文件数`，便于定位。

## 时效目标

| 环节 | 目标 |
|---|---|
| 源站更新 → 发布侧构建完成 | ≤ 15 分钟（定时任务粒度 30 分钟） |
| 上传 → 客户端自动更新 | ≤ 60 分钟 |
| 手动检查 | 即时 |
