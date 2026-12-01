# data/

开发期的运行时数据目录。

- `regions/` — 分辨率标定配置（提交占位）
- `icons/` — 开发期图标缓存（提交占位）
- `kb/` — 运行时知识库（**不提交**，见 `.gitignore`）
- `tft_fire.db` — 本地对局数据库（**不提交**）

安装包内置的 KB 基线在 `apps/desktop/resources/kb-baseline/`；
用户运行时更新在 `<userData>/kb/`。
