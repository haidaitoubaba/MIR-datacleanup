# MIR Cleanup 正式网页版 · 封存版

验收并封存于 2026-11-26。验收环境为 macOS arm64、Python 3.15.2。

封存包包含验收通过的源码、启动文件、依赖锁定清单和源码 SHA-256 校验表。

如需恢复，解压后进入该文件夹，使用 Python 3.15.2 重建依赖并启动。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
./"Open PCA Review.command"
```

默认地址为 http://127.0.0.1:8515/。如需与当前实例同时运行，可在启动时设置 MIR_PCA_PORT 使用另一个空闲端口。启动后可从首页打开已有 Cleanup 会话。
