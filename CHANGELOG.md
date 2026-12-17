# Changelog

本文件记录值得注意的变更，格式参考 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)，
日期为 UTC+8。项目尚年轻，只记录真实发生的事件。

## [Unreleased]

### Fixed

- **Python 3.10 / 3.11 无法运行源码**：`discovery/usn.py` 与 `ui_dialogs.py` 中共 13 处使用了 Python 3.12 才放宽的 f-string 语法（表达式内嵌套同引号 / 反斜杠），在 README 声明支持的 3.10 / 3.11 上直接 `SyntaxError`。已全部改为等价的 `.format()` / 字符串拼接，输出内容不变。
- **未装可选依赖时主程序无法启动**：`thirdparty.py` 在 `tkinterdnd2` / `sv_ttk` 导入失败时只设置降级标志、却没有定义 `TkinterDnD` / `DND_FILES` / `sv_ttk` 变量，而 `main.py` 与 `ui_dialogs.py` 无条件 `from thirdparty import ...`，导致全新安装的环境 `import main` 直接 `ImportError`。已补齐降级变量，「优雅降级」现在名副其实。
- **`pip install -r requirements.txt` 在中文 Windows 上失败**：pip 按系统区域设置（GBK）解码含中文注释的 UTF-8 文件，报 `UnicodeDecodeError`。已为 `requirements.txt` 添加 UTF-8 BOM。
- 缺少 `PySide6` 时，Qt 相关测试改为 `SkipTest` 跳过，不再让整套件报错。

### Added

- `MAINTAINERS.md`、`ROADMAP.md`、`CHANGELOG.md`、`docs/MAINTENANCE_LOG.md`：明确维护者、计划与真实维护留痕
- GitHub Issue / PR 模板，把索引失败、编码问题、命中位置错误、UI 缺陷变成结构化报告
- `tools/check_public_repo.py` 与本地维护检查：`python -m compileall -q search_app tools`、`python tools/check_public_repo.py`
- `requirements.txt` 补充 `tkinterdnd2` 与 `sv-ttk`（可选界面增强，缺失时自动降级）
- `search_app/tests/test_source_compat.py`：源码兼容性回归测试（8 个用例，纯标准库），
  防止上述 4 类修复回退。含检测器自检（必须能识别 PEP 701 写法、且不得误报合法 f-string），
  并已通过变异测试验证——把 bug 逐个塞回时测试确实会失败。

## [2026-11-21] — 源码公开

### Added

- 发布清洗后的 Python / Qt 源码树、discovery 模块、测试套件、架构与安全文档、构建脚本，共 195 个文件约 5.3 MB
- `LICENSE`（MIT）、公开版 `README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`THIRD_PARTY_NOTICES.md` 与严格的 `.gitignore`

### Changed

- 文档与构建脚本中的本机绝对路径改为相对路径
- PyInstaller spec 中的可选 SumatraPDF 二进制改为「存在时才打包」

### Removed

- 约 19 GB 本地索引库、EXE / DLL / PYD、虚拟环境、运行配置、实名与商业材料
- 历史内部文档中的一个旧令牌值（已脱敏）

## [2026-11-04] — Windows 体验版 `windows-2026-11-03`

### Added

- 首个公开预发布 `JingzaiSearch-Windows-2026-11-03.zip`（202,110,839 字节），附 SHA-256 与随附第三方许可文本
- Release 说明包含正文检索、命中位置 / 上下文、空资料库启动方式与校验值
