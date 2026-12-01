# crawler（发布端，不随客户端分发）

## C1：datatft 基础层

```bash
npm run crawl:datatft                  # 自动选择最高赛季
npm run crawl:datatft -- --season 19
```

输出：`data/kb/dev/set-<season>/kb.json`。

## C2：tftable 攻略层

```bash
npm run crawl:tftable
npm run crawl:tftable -- --limit 3     # 只抓前 3 套，调试用
```

- tftable 是 Next.js SSR，直接解析 `__NEXT_DATA__`；每套阵容一个详情页。
- 输出：`data/kb/dev/set-19/comps.json`（核心棋子、变体、装备优先级矩阵、胜率）。

## C2：tftactics 攻略层

```bash
npm run crawl:tftactics
```

- 数据以 `JSON.parse('[...]')` 内嵌在 `main.*.chunk.js`，用 acorn AST 提取，不需要 Playwright。
- 输出：`data/kb/dev/set-19/tftactics_comps.json`（tier、站位 p1–p28、装备、carrousel）。

## C2：神器/纹章 × 阵容适配度

```bash
npm run crawl:tierlist
```

- tftable `/item-tierlist`，SSR 解析 `__NEXT_DATA__` 的 `dataset.tabs`。
- 输出：`data/kb/dev/set-19/item_tierlist.json`（strength、载体、搭配两件、窗口/样本量）。

## C3：KB 打包

```bash
npm run build:kb
```

- 输入：`data/kb/dev/set-19/{kb,comps,tftactics_comps}.json` + 内置 `rules.json`
- 输出：`dist/kb/<kbVersion>/` 与稳定入口 `dist/kb/manifest.json`
- manifest 含逐文件 size + sha256；规则先过 `rules.schema.json`。

网络请求只在发布端执行；客户端只下载 KB 包。
