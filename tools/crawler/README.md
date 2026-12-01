# crawler（发布端，不随客户端分发）

## C1：datatft 基础层

```bash
# 自动选择最高赛季
npm run crawl:datatft

# 指定赛季
npm run crawl:datatft -- --season 19
```

输出：`data/kb/dev/set-<season>/kb.json`（已 gitignore）。

- 赛季 JSON 的 URL hash 每次部署会变：脚本先抓 `datatft.com/comp/rank`，解析内联 `h5-data-preload` 的 `urls` 映射。
- 归一化模型在 `services/core/src/tft_fire/kb/models.py`，核心逻辑在 `kb/datatft.py`。
- 只使用 Python 标准库 + 项目已有 pydantic；不读游戏内存、不自动操作。
- 网络请求只在发布端执行。
