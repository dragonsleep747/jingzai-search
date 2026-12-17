# 维护日志 / Maintenance log

本文件只记录**已经发生、可验证**的维护动作，作为项目活跃维护的公开留痕。
不记录会变化的指标（star、下载量），也不记录任何用户数据。

## 2026-12-17 (UTC+8)

修复源码公开后首次在干净环境验证时发现的 4 类真实缺陷（此前只跑过语法编译，未跑过测试套件）：

- **Python 3.10 / 3.11 无法解析源码**：用 `ast.parse` 逐文件扫描全部 139 个 `.py`（忽略 pyc 缓存），定位并修复 `discovery/usn.py` 1 处、`ui_dialogs.py` 12 处 Python 3.12 专属 f-string 语法。修复后 3.10 下 139 个文件全部解析通过。
- **缺可选依赖即崩溃**：`thirdparty.py` 补齐 `TkinterDnD` / `DND_FILES` / `sv_ttk` 的降级变量；现在未装 `tkinterdnd2` / `sv-ttk` 时 `import main` 成功并按设计降级。
- **中文 Windows 无法安装依赖**：`requirements.txt` 加 UTF-8 BOM，修复 GBK 解码导致的 `UnicodeDecodeError`。
- **测试套件**：缺 `PySide6` 时相关模块改为跳过。修复前 `run_tests.py` 为 `FAILED (failures=1, errors=13)` 且只能收集到 119 个测试；修复后 `Ran 376 tests ... OK (skipped=109)`，退出码 0。
- 新增回归证据：`.venv` 隔离环境下按 README 流程安装并运行全部测试。

### 回归测试（同一提交内追加）

- 新增 `search_app/tests/test_source_compat.py`（8 个用例，仅用标准库）：tokenize 静态扫描 PEP 701 专属 f-string（表达式内反斜杠 / 复用外层引号）、`ast.parse` 全量解析、核对各模块 `from thirdparty import` 的每个名字都真实存在、`requirements.txt` 的 UTF-8 BOM 与可选依赖条目。
- 检测器自带自检：必须能识别 PEP 701 写法，且不得误报合法 f-string。
- **变异测试**验证其真实有效：还原 1 处 PEP 701 f-string → `FAILED (failures=2)`；删掉 `sv_ttk` 降级变量 → `FAILED (failures=2)`；去掉 BOM → `FAILED (failures=1)`；全部还原后 `OK`。
- 全量套件：`Ran 400 tests ... OK`（392 + 新增 8）。

## 2026-11-22 (UTC+8)

- 将本次两条自建提交的作者 / 提交者身份统一为仓库所有者 `dragonsleep747 <dragonsleep747@gmail.com>`，避免本机别名邮箱在 GitHub 上显示为另一个账号；仅重写这两条提交，初始提交与 Windows 体验版 Release 不变。
- 新增 `MAINTAINERS.md`、`ROADMAP.md`、`CHANGELOG.md` 与本文档，明确唯一维护者、后续计划与版本记录。
- 新增 GitHub Issue / PR 模板，把「索引失败、编码问题、命中位置错误、UI 缺陷」变成可复现的结构化报告；模板要求提交者确认不含真实资料与密钥。
- 新增 `tools/check_public_repo.py`：检查禁止产物（数据库、EXE/DLL/PYD、压缩包、超大文件）、本机绝对路径与密钥形态字符串。
- 本地维护检查：`python -m compileall -q search_app tools`、`python tools/check_public_repo.py`。
- 本地验证：上述两条命令均为 exit 0 / PASS。

## 2026-11-21 (UTC+8)

- 从约 19 GB 的本地工作区按白名单整理出 195 个公开文件（约 5.3 MB），推送到 `main`（提交 `23d1b9e`），保留原 `Initial commit` 与 Windows 体验版 Release。
- 为源码添加 MIT 许可证，编写公开 README、贡献指南、安全策略与第三方组件说明。
- 清理文档与构建脚本中的本机绝对路径，脱敏历史内部文档中的旧令牌值。
- 核验 GitHub 已识别主语言 Python、许可证 MIT；Release 资产、标签与 SHA-256 未改变。

## 复现方式

```powershell
python -m compileall -q search_app tools
python tools/check_public_repo.py
python search_app\tests\run_tests.py
```
