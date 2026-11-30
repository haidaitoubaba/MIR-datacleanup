# MIR Cleanup 正式网页版 · v1.0.1

## 从 ZIP 启动

1. [下载 MIR-Cleanup-Web-v1.0.1.zip](https://github.com/haidaitoubaba/MIR-datacleanup-web/releases/download/v1.0.1/MIR-Cleanup-Web-v1.0.1.zip)，在 Finder 里双击 ZIP 解压，然后打开解压后的 `MIR Cleanup Web Frozen 2026-11-26` 文件夹。
2. 如需安装 Python，从 [Python 官方 macOS 下载页](https://www.python.org/downloads/macos/) 安装 Python 3.15.2。验收环境为 Apple Silicon Mac、Python 3.15.2。
3. 双击文件夹里的 `Open MIR Clean Up App.command`。请把解压出的文件放在一起。第一次启动需要联网，启动文件会自动安装依赖。
4. 浏览器会打开 [http://127.0.0.1:8515/](http://127.0.0.1:8515/)。若浏览器没有自动打开，可以手动访问这个地址。使用时保持终端窗口开着。
5. 首页选 **New session…** 可从参考 Excel 和 OPUS 光谱文件夹新建会话，或选 **Open desktop session…** 打开已有会话。使用完毕后，在终端里按 **Control+C** 停止网页。

如果双击启动文件没有反应，可以在终端运行。以下以 ZIP 解压在 Downloads 为例。

```bash
cd ~/Downloads/"MIR Cleanup Web Frozen 2026-11-26"
bash "./Open MIR Clean Up App.command"
```

## 按验收时的依赖版本恢复

在解压后的目录里使用 Python 3.15.2 创建环境并安装锁定的依赖。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
bash "./Open MIR Clean Up App.command"
```

如需在另一个空闲端口启动，可以在启动命令前设置 `MIR_PCA_PORT`。
