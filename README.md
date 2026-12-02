# TFT-fire

只读、只建议、不替用户操作的云顶之弈实时指导叠加层（Windows）。

文档入口：

- [设计.md](docs/设计.md)：产品、边界、数据策略
- [架构.md](docs/架构.md)：分层、契约、数据融合、性能、目录
- [ROADMAP.md](docs/ROADMAP.md)：逐项推进表与当前进度
- [hotfix-runbook.md](docs/hotfix-runbook.md)：热补更新流程与 SLA
- [advice-model.md](docs/advice-model.md)：纹章/转职、重铸、三纹章局的决策模型
- [kb-emblem.md](docs/kb-emblem.md)：纹章局算法、羁绊计数规则与数据缺口
- [rules-dsl.md](docs/rules-dsl.md)：规则 DSL
- [adr/](docs/adr/)：关键决策记录
- [measurements/](docs/measurements/)：数据源实测快照
- [research/](docs/research/)：参考项目调研

## 环境要求

- Windows 10/11 x64
- Node.js 20.19+（本机为 24）
- Python 3.11+（本机为 3.12）
- [uv](https://docs.astral.sh/uv/)

## 首次运行

```bash
# 1. 安装前端依赖（Electron 走 npmmirror 镜像，见 .npmrc）
npm install

# 2. 创建 Python 虚拟环境并安装后端依赖
npm run setup:py

# 3. 启动（Electron 会自动拉起 Python sidecar）
npm run dev
```

关闭主窗口不会退出：应用常驻托盘，可从托盘菜单显示/退出。

## 常用命令

| 命令                      | 作用                                    |
| ------------------------- | --------------------------------------- |
| `npm run dev`             | 启动 Electron（自动拉起 sidecar）       |
| `npm run build`           | 构建 main / preload / renderer          |
| `npm run typecheck`       | TypeScript 类型检查                     |
| `npm run lint`            | ESLint + ruff                           |
| `npm run format:check`    | Prettier 检查                           |
| `npm run test:py`         | 后端集成测试（真实启动 sidecar）        |
| `npm run protocol:gen`    | pydantic → JSON Schema → TS 类型        |
| `npm run protocol:check`  | 契约漂移检查（CI 使用）                 |
| `npm run version:check`   | 三处版本号一致性检查                    |
| `npm run crawl:datatft`   | 基础层：datatft 赛季 JSON → KB          |
| `npm run crawl:tftable`   | 攻略层：tftable 阵容/装备优先级         |
| `npm run crawl:tftactics` | 攻略层：tftactics 阵容 tier + 站位      |
| `npm run crawl:tierlist`  | 神器/纹章 × 阵容适配度（item-tierlist） |
| `npm run build:kb`        | 生成带 manifest 的 KB 包到 `dist/kb/`   |
| `npm run build:sidecar`   | PyInstaller 打包 Python sidecar         |
| `npm run package`         | sidecar + NSIS 安装包（自动走国内镜像） |

安装包输出：`dist/app/TFT-fire-<version>-setup.exe`。

## 单独调试后端

```bash
# 固定端口 8765；Swagger 默认关闭
npm run backend:dev
npm run backend:dev -- --dev-docs   # 打开 http://127.0.0.1:8765/docs

curl http://127.0.0.1:8765/health
```

## 知识库更新

- 客户端启动后检查 KB manifest；运行中每 30 分钟一次；主窗可手动“检查知识库更新”。
- 配置更新地址：`userData/config.json` 的 `kb.manifestUrl`，或环境变量 `TFT_KB_MANIFEST_URL`。
- 下载校验通过后原子切换，并通知 Core 热加载；失败保留旧版本。
- 发布侧流程与 SLA 见 [docs/hotfix-runbook.md](docs/hotfix-runbook.md)。

## 开发 / 便携数据目录

```bash
# 配置与日志默认在 %APPDATA%/TFT-fire；可用环境变量覆盖
TFT_USER_DATA_DIR=./tmp/userdata npm run preview
```

## 目录

```
apps/desktop/        Electron + React（main / preload / renderer / resources）
services/core/       Python FastAPI sidecar（api → application → domain）
packages/protocol/   契约：pydantic 生成的 TS 类型 + IPC 通道
tools/               发布端脚本（爬虫 / KB / 模板生成）
data/                开发期运行时数据（KB 基线在 apps/desktop/resources/kb-baseline）
docs/                设计与架构文档
```

## 当前进度（M0 + KB，下一步 V1 采集循环）

- [x] Electron 壳 + React 界面 + 透明悬浮窗 + 托盘常驻
- [x] FastAPI sidecar：握手（动态端口 + token）、`/health`、`/v1/state`、`/v1/frames`、WS 事件
- [x] 主进程工程化：日志、配置迁移、预检、崩溃捕获、IPC 拆分
- [x] 契约：pydantic → JSON Schema → TS + 漂移检查
- [x] 规则 DSL：`rules.json` + `rules.schema.json` + schema 校验测试
- [x] C1 datatft 基础层爬虫：赛季 JSON 定位 → 归一化 KB（pydantic 校验）
- [x] C2 攻略层：tftable 29 套全详情 + tftactics 33 套（tier/站位）
- [x] C3 build_kb：基础层 + 攻略层 + 规则 → manifest + sha256
- [x] C4 Core 加载 KB（sha256 校验 + status/reload API）
- [x] C5 客户端热补更新（启动/30–60 分钟/手动，原子切换 + Core 热加载）
- [x] 纹章数据：22 个纹章装备中 21 个映射到羁绊；159 条阵容纹章统计
- [x] 神器/纹章适配度：21 神器 + 19 纹章、111 条 placement（`item_tierlist.json`）
- [x] V1 采集循环：主屏 2fps 截图 → Core，实时帧预览
- [x] 安全基线：CSP、token 头鉴权（REST/WS）、帧大小上限、docs 默认关闭
- [x] 截屏预览（优先游戏窗口）
- [x] 打包链路：PyInstaller sidecar + electron-builder NSIS
- [x] NSIS 安装包实测（`dist/app/TFT-fire-0.1.0-setup.exe`）
- [ ] 连续截屏 / 识别管线
- [ ] KB 抓取与更新器
