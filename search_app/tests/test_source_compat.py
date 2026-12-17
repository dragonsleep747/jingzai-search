# -*- coding: utf-8 -*-
"""源码兼容性回归测试。

守护 2026-12-17 修复的三类问题不再回退：

1. **PEP 701 专属 f-string**：Python 3.12 才允许在 f-string 表达式里复用外层引号、
   或出现反斜杠；3.10 / 3.11 会直接 SyntaxError。检测分两层：
   - ``tokenize`` 静态扫描：表达式内出现反斜杠（所有版本可检出）、表达式内复用外层
     引号（3.12+ 分词器才会给出完整 f-string token）。这层让 3.12+ 也能拦住回退。
   - ``ast.parse``：在 3.10 / 3.11 上，任何 PEP 701 写法都会直接报错，兜底全量。
2. **可选依赖降级**：`thirdparty` 必须始终导出 main.py / ui_dialogs.py 导入的全部名字，
   缺 `tkinterdnd2` / `sv-ttk` 时才能真正优雅降级而不是 ImportError。
3. **依赖清单可安装**：`requirements.txt` 必须带 UTF-8 BOM，否则中文 Windows（GBK
   区域设置）下 `pip install -r` 会抛 UnicodeDecodeError。

只用标准库，不依赖任何第三方包。
"""
import ast
import io
import pathlib
import sys
import tokenize
import unittest

_APP = pathlib.Path(__file__).resolve().parent.parent      # search_app/
_REPO = _APP.parent                                        # 仓库根

# thirdparty 必须始终存在的导出（main.py / ui_dialogs.py 会无条件 from thirdparty import）
_REQUIRED_THIRDPARTY_NAMES = (
    'TkinterDnD', 'DND_FILES', '_DND_AVAILABLE',
    'sv_ttk', '_SVTTK',
    '_HOTKEY_OK', 'quickwin', 'anim', 'winchrome', 'websearch',
    '_TRAY_OK', '_tray_mod', '_QA_OK', 'qa_win', '_GRAPH_OK', 'graph_html',
)

_OPTIONAL_UI_DEPS = ('tkinterdnd2', 'sv-ttk')

_SKIP_DIRS = {'__pycache__', '.git', '.venv', '.venv-qt', 'build', 'dist',
              'site-packages', 'node_modules', 'backup'}

_BS = chr(92)  # 反斜杠，避免在源码里直接写易混淆的转义

# 仅供自检：其中两行在 3.10 / 3.11 上是语法错误，检测器必须能报出来。
_PEP701_SAMPLE = (
    "d = {'k': 1}\n"
    "a = f\"{d['k']} 条\"\n"                                  # 合法：表达式用另一种引号
    "b = f'{d['k']} 条'\n"                                    # 非法：复用外层单引号
    "c = f'" + _BS + _BS + "." + _BS + _BS
    + "{v.rstrip(\"" + _BS + _BS + "/\")}'\n"                 # 非法：表达式内含反斜杠
)

# 仅供自检：全部是 3.10 也能解析的写法，检测器不得误报。
_VALID_SAMPLE = (
    "d = {'k': 1}\n"
    "a = f\"{d['k']} 条\"\n"
    "b = 'L{}-{}'.format(d['k'], 2)\n"
    "c = f\"{d['k']}\" + ' 命中'\n"
)


def _find_pep701_only_fstrings(source: str):
    """返回 [(行号, 说明)]：列出只有 Python 3.12+ 才能解析的 f-string。"""
    findings = []
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError) as exc:
        findings.append((getattr(exc, 'lineno', 0) or 0,
                         'tokenize failed: {!r}'.format(exc)))
        return findings

    for tok in tokens:
        if tok.type != tokenize.STRING:
            continue
        text = tok.string
        i = 0
        while i < len(text) and text[i] not in '"\'':
            i += 1
        if 'f' not in text[:i].lower():
            continue
        delim = text[i:i + 3] if text[i:i + 3] in ('"""', "'''") else text[i]
        body = text[i + len(delim):]

        depth = 0
        j = 0
        reason = None
        while j < len(body):
            ch = body[j]
            if ch == _BS:
                if depth > 0:
                    reason = '表达式内出现反斜杠'
                    break
                j += 2
                continue
            if ch == '{':
                if body[j + 1:j + 2] == '{':
                    j += 2
                    continue
                depth += 1
            elif ch == '}':
                if body[j + 1:j + 2] == '}':
                    j += 2
                    continue
                depth = max(0, depth - 1)
            elif depth > 0 and len(delim) == 1 and ch == delim:
                reason = '表达式内复用外层引号 {}'.format(delim)
                break
            j += 1

        if reason:
            findings.append((tok.start[0], '{} :: {}'.format(reason, text[:90])))
    return findings


def _iter_source_files():
    for path in sorted(_REPO.rglob('*.py')):
        if any(part in _SKIP_DIRS for part in path.parts):
            continue
        yield path


class TestSourceCompatibility(unittest.TestCase):
    def test_detector_flags_pep701_only_syntax(self):
        """自检：检测器本身必须有效，否则本文件就是假的安全感。"""
        hits = _find_pep701_only_fstrings(_PEP701_SAMPLE)
        self.assertTrue(hits, msg='检测器未能识别任何 PEP 701 专属写法')
        if sys.version_info >= (3, 12):
            # 3.12+ 分词器给出完整 f-string token，两处都能检出
            self.assertGreaterEqual(len(hits), 2, msg='3.12+ 上应同时检出引号复用与反斜杠')

    def test_detector_does_not_flag_valid_fstrings(self):
        """自检：不得误报，否则会把整个仓库判成不合规。"""
        self.assertEqual(_find_pep701_only_fstrings(_VALID_SAMPLE), [],
                         msg='检测器误报了合法的 f-string')

    def test_no_pep701_only_fstrings_in_sources(self):
        bad = []
        for path in _iter_source_files():
            try:
                src = path.read_text(encoding='utf-8-sig')
            except Exception:
                continue
            for line, note in _find_pep701_only_fstrings(src):
                bad.append('{}:{}: {}'.format(path.relative_to(_REPO), line, note))
        self.assertEqual(bad, [], msg='以下 f-string 需要 Python 3.12+，与 README 声明的 3.10+ 不符:\n'
                                     + '\n'.join(bad))

    def test_every_source_parses(self):
        bad = []
        for path in _iter_source_files():
            try:
                ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
            except SyntaxError as exc:
                bad.append('{}:{}: {}'.format(path.relative_to(_REPO), exc.lineno, exc.msg))
        self.assertEqual(bad, [], msg='源码无法解析:\n' + '\n'.join(bad))

    def test_thirdparty_exports_all_imported_names(self):
        import thirdparty
        missing = [n for n in _REQUIRED_THIRDPARTY_NAMES if not hasattr(thirdparty, n)]
        self.assertEqual(missing, [], msg='thirdparty 缺少降级导出，缺可选依赖时会 ImportError: '
                                         + ', '.join(missing))

    def test_thirdparty_import_lists_are_satisfied(self):
        """直接核对各模块从 thirdparty 导入的每个名字都真实存在。"""
        import thirdparty
        problems = []
        for path in _iter_source_files():
            try:
                tree = ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module == 'thirdparty':
                    for alias in node.names:
                        if not hasattr(thirdparty, alias.name):
                            problems.append('{}: from thirdparty import {}'.format(
                                path.relative_to(_REPO), alias.name))
        self.assertEqual(problems, [], msg='导入的名字在 thirdparty 中不存在:\n' + '\n'.join(problems))

    def test_requirements_txt_is_pip_decodable(self):
        raw = (_APP / 'requirements.txt').read_bytes()
        self.assertTrue(raw.startswith(b'\xef\xbb\xbf'),
                        msg='requirements.txt 缺少 UTF-8 BOM：中文 Windows 下 pip 会按 GBK 解码而报错')

    def test_optional_ui_deps_are_documented(self):
        text = (_APP / 'requirements.txt').read_text(encoding='utf-8-sig').lower()
        for dep in _OPTIONAL_UI_DEPS:
            self.assertIn(dep, text, msg='requirements.txt 未列出可选界面依赖 {}'.format(dep))


if __name__ == '__main__':
    unittest.main()
