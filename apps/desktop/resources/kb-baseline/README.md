# KB baseline

This directory ships inside the installer as the offline baseline knowledge base.
Runtime updates are written to `<userData>/kb/` and never touch this folder.

Populate it with the output of `tools/build_kb` once the crawler lands
(see docs/设计.md §5.4).
