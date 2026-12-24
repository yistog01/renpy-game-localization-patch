# Ren'Py 引擎机制要点

`SKILL.md` 不展开的实现细节放这里。所有做法都只改 `game/tl/<LANG>/`，不改原版资源。

## 1. 目录与脚本形态

- `<game>/`：脚本、资源、`tl/`；`renpy/`：引擎源码（`common/*.rpy`、`_errorhandling.rpym`）；`lib/`；`*.exe`（支持命令行子命令）。
- `.rpy` 源码与 `.rpyc` 字节码并存；发行版常只有 `.rpyc` 并封在 `game/archive.rpa`。
- 读 `script_version.txt`、`renpy/vc_version.py` 确定引擎与 Python 版本；用游戏自带 `lib/py3-windows-x86_64/python.exe` 匹配 marshal 版本再反编译。

## 2. RPA 与标识符对齐

- RPA-3.0 用 `scripts/rpa.py list/unpack/pack` 读写；key 以原版文件头为准（常见 `0x42424242`）。
- `game/` 根的反编译 `.rpy` 与 `archive.rpa` 内同名 `.rpyc` 同时存在会重复分配标识符，补丁在真实安装上全部 miss。**正解**：`scripts/strip_scripts_from_rpa.py` 生成纯资源 rpa 替换工程副本里的原 rpa，工程只保留一份脚本。
- 翻译块标识符 = `label + 原文 md5`，与行号无关；反编译与改动原文都会改变 md5。

## 3. 翻译层

- 字符串表：`translate <LANG> strings:` 的 `old` / `new`，运行时 `translate_string()` 查表；界面串与角色显示名都走这里。
- 对话块：`translate <LANG> <label>_<md5>:`，只改 `new` 行。
- 模板：`"<exe>" "<工程绝对路径>" translate <lang>` 生成 `game/tl/<lang>/*.rpy`；`compile` 生成 `.rpyc`。
- `translate <LANG> style <name>:` 只影响该语言下的样式。

## 4. 语言机制

- `_init_language()` 优先级：`RENPY_LANGUAGE` 环境变量 > `config.language` > `preferences.language`。
- `Language(None)` 是原语言，`Language("chinese")` 是中文。
- 源码硬编码 `config.language` 时，在 `init 999 python:` 里置 `None` 抵消。
- 首启默认中文：`init 0 python:` 设 `config.default_language = "chinese"`（仅首次生效）。
- 语言切换框：`tl/<LANG>/zz_language.rpy` 用 `init offset = 1` 完整复制原版 `screen preferences()`，只追加 Language 区，`textbutton "中文" action Language("chinese") text_font "tl/<LANG>/fonts/xxx.ttf"`（保证英文界面下「中文」不是方框）。复制必须完整，漏掉原 screen 的元素会丢主页图或按钮。
- 中文字体：默认 `DejaVuSans` 无汉字。改 `gui.*_font` 不够，运行时 `style.font` 会被 `style.rebuild()` 冲掉。**正解**：`init 999 python:` 注册 `config.language_callbacks[LANG]` / `[None]`，对 `renpy.style.styles`（键是 tuple，如 `('default',)`，需解包）做全量 sweep；切回原语言还原；硬编码字体的自定义样式补 `translate <LANG> style <name>: font "..."`。
- 不在 screen 里写死中文字面量，否则切回原语言、字体还原后显示方框。

## 5. 插值与默认名

- `[var]` 直出；`[var!t]` 对变量值查翻译表。
- 玩家名是普通字符串（如变量 `p` / `name`）时，正文里的 `[p]` / `[name]` 要写 `[p!t]` / `[name!t]` 才会显示本地化默认名；`Character("[p]")` 的 namebox 走 say name 通道，不需要 `!t`。
- `text "[n]"` 这类纯插值标题因 `substitute()` 发生在 `translate_string()` 之后，翻译表查不到，需单独补 `old "[n]" / new "<译名>"`。
- `Character("Name")` 的显示名、`renpy.input` 的提示与默认名不进模板，手动加进 `strings:`。
- 不要硬编码角色译名替换变量；用 `!t` 保留玩家自定义名的能力。

## 6. 打包形态

- 补丁只含 `tl/<LANG>/`：`.rpy`、`.rpyc`、字体、中文按钮图。
- 需要覆盖原版同名脚本里的默认名或语言硬编码时，用 `zz_` 前缀归档（归档按文件名降序加载；松散 `.rpy` 优先于归档内 `.rpyc`）。
- 纯 tl-only 补丁：删除即还原原版。更新补丁时旧版另存备份目录。
