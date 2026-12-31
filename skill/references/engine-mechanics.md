# Ren'Py 引擎机制要点

## 初读：引擎概览

Ren'Py 是面向视觉小说与文字冒险游戏的脚本驱动引擎。第一次阅读本文件时，只需理解它在本地化中扮演的角色与可用的操作入口，具体步骤留到执行对应阶段时查阅：

- **用来做什么**：从 `game/` 目录加载脚本与资源，渲染界面，处理输入、存档与偏好，播放音视频，并提供语言与翻译层。
- **提供哪些操作与扩展点**：`.rpy` 脚本与 `.rpyc` 字节码、RPA 资源归档、`game/tl/<LANG>/` 翻译层（`translate <LANG> strings:` 字符串表与 label+MD5 对话块）、语言切换接口（`Language(...)`、`renpy.change_language()`、`preferences.language`）、`screen` 与 `style` 界面样式系统、文本插值 `[var]` / `[var!t]`、`renpy.input` 等界面入口。
- **本地化会碰到的层面**：引擎字符串与通用界面话术、角色显示名与默认名、游戏自定义信息菜单、未进入模板的字面量，以及字体与样式映射。
- **阅读建议**：初次只建立「引擎做什么、有哪些操作」的认知即可；进入各阶段后再按需细读 §1–§6 的机制与步骤。

`SKILL.md` 不展开的实现细节放在这里。所有改动都限定在 `game/tl/<LANG>/` 内，原版资源保持只读。

## 1. 目录与脚本形态

- `<game>/`：脚本、资源、`tl/`；`renpy/`：引擎源码（`common/*.rpy`、`_errorhandling.rpym`）；`lib/`；`*.exe`（支持命令行子命令）。
- `.rpy` 源码与 `.rpyc` 字节码并存；发行版常只有 `.rpyc` 并封装在 `game/archive.rpa`。
- 读取 `script_version.txt`、`renpy/vc_version.py` 确定引擎与 Python 版本；用游戏自带 `lib/py3-windows-x86_64/python.exe` 匹配 marshal 版本后再反编译。

## 2. RPA 与标识符对齐

- RPA-3.0 用 `scripts/rpa.py list/unpack/pack` 读写；密钥以原版文件头为准（常见 `0x42424242`）。
- `game/` 根目录的反编译 `.rpy` 与 `archive.rpa` 内同名 `.rpyc` 同时存在时，会重复分配翻译标识符，导致补丁在真实安装上全部 miss。处理方式：用 `scripts/strip_scripts_from_rpa.py` 生成纯资源 rpa 替换工程副本中的原 rpa，工程内只保留一份脚本。
- 翻译块标识符 = `label + 原文 md5`，与行号无关；反编译或改动原文都会改变 md5。

## 3. 翻译层

- 字符串表：`translate <LANG> strings:` 的 `old` / `new`，运行时由 `translate_string()` 查表；界面串与角色显示名都走这里。
- 对话块：`translate <LANG> <label>_<md5>:`，只改 `new` 行。
- 模板：`"<exe>" "<工程绝对路径>" translate <lang>` 生成 `game/tl/<lang>/*.rpy`；`compile` 生成 `.rpyc`。
- `translate <LANG> style <name>:` 只影响该语言下的样式，且不会继承原样式的其余属性：块内只写 `font` 会令该样式字号、配色等回到默认值。它适合局部覆盖少量属性；整体切换字体宜用 §4 的语言级字体映射。

## 4. 语言机制

- `_init_language()` 优先级：`RENPY_LANGUAGE` 环境变量 > `config.language` > `preferences.language`。
- `Language(None)` 是原语言，`Language("chinese")` 是中文。
- 游戏源码硬编码 `config.language` 时，在 `init 999 python:` 里置 `None` 抵消。
- `config.default_language` 只在 `persistent._set_preferences` 为 False（首次运行）时由 `renpy/common/00defaults.rpy::_apply_default_preferences` 应用；已有持久化偏好的玩家保留自己的语言选择。默认工作流通过设置页的语言按钮切换语言，不以 `config.default_language` 默认启用中文。`config.language` 会覆盖玩家设置，仅用于确实需要强制单一语言的场景。

### 4.1 语言切换界面（默认做法）

默认在 `tl/<LANG>/zz_language.rpy` 用 `init offset = 1` 完整复制原版 `screen preferences()`，在合适位置追加 Language 区：

```renpy
textbutton "English" action Language(None)
textbutton "中文" action Language("chinese") text_font "tl/chinese/fonts/<ChineseUIFont>.ttf"
```

复制时保留原 screen 的全部控件与样式引用。`中文` 按钮显式指定中文字体路径，因此英文模式下也能正常显示汉字。

**语言特供版例外**：整部游戏固定为单一语言、游戏内没有语言切换入口、仅界面文字尚未本地化时，不添加语言按钮，也不新增语言层；直接沿游戏的默认语言路径本地化界面：把默认显示的界面字符串与字体在原位置改为中文（例如替换默认路径/默认语言对应的 `strings` 或界面脚本文案，并替换其字体），游戏启动即呈现中文界面。

### 4.2 中文模式整体映射与语言名例外（默认）

添加语言按钮后，默认按当前显示语言整体使用对应字体：

- **中文模式**：所有显示文字（含数字、拉丁字母、存档日期、未翻译英文等）使用对应角色的中文字体；仅 `English` 语言名按钮保留原版英文字体。
- **英文模式**：所有文字使用原版字体；仅 `中文` 语言名按钮显式使用中文字体（与英文界面 Language 下「中文」两字的呈现对称）。
- 这样中文与数字/拉丁字母混排时字体风格统一，切回原语言时又能完整还原。

实现方式是 `config.font_name_map` 字符串别名 + `config.language_callbacks`：`TextSegment.take_style()` 与 `{font=...}` 标签查询 `config.font_name_map.get(font, font)`，把原字体名换成中文字体路径后由 `get_font()` 加载；style 对象不被修改，切换语言时引擎重建样式并清理字体缓存，双向还原准确。

```python
init 999 python:
    # English 语言名按钮专用：原始原字体，须在写入 font_name_map 之前创建
    _en_label_font = FontGroup().add("OriginalUI.ttf", None, None)

    _aliases = {
        "OriginalUI.ttf": "tl/chinese/fonts/<ChineseUIFont>.ttf",
        "OriginalBody.ttf": "tl/chinese/fonts/<ChineseBodyFont>.ttf",
    }
    _prev = {}

    def _apply_font_aliases():
        nm = renpy.config.font_name_map
        for k, v in _aliases.items():
            if k not in _prev:
                _prev[k] = nm.get(k)
            nm[k] = v

    def _restore_font_aliases():
        nm = renpy.config.font_name_map
        for k, old in list(_prev.items()):
            if old is None:
                nm.pop(k, None)
            else:
                nm[k] = old
        _prev.clear()

    renpy.config.language_callbacks["chinese"].append(_apply_font_aliases)
    renpy.config.language_callbacks[None].append(_restore_font_aliases)
```

要点：

- **语言名按钮**：中文模式下的 `English` 按钮用 `text_font _en_label_font`；`FontGroup.segment()` 输出的字体名由 `TextSegment.subsegment()` 直接设到子段 `seg.font`，不再经过 `font_name_map`，因此绕开中文别名、加载原版英文字体。`FontGroup.add()` 拒绝已在 `font_name_map` 中的字体名，故须在写入别名之前创建（放在 `init 999 python:` 顶层即可）。英文模式下的 `中文` 按钮按 §4.1 显式指定中文字体路径。
- 若创作者希望中文模式下部分字符保留原字体，可把 `font_name_map` 的值改为按码段分流：`g = FontGroup(); g.add("OriginalUI.ttf", None, None); g.add("<ChineseUIFont>.ttf", start, end)`，仅对目标码段 `add()`。此为非默认选项。
- `config.font_replacement_map` 作用于 `get_font()` 层，按 `(font, bold, italics)` 整体替换字体文件，同样会作用于显式指定的语言按钮字体（需为 bold / italics 组合分别登记）；适合无需语言名例外的整段替换，或配合上述原始字体 FontGroup 使用。

**Ren'Py 7（如 7.3.5）没有 `config.font_name_map`**，直接套用上面的代码会在 `_init_language()` 阶段抛 `AttributeError: 'module' object has no attribute 'font_name_map'`，游戏无法进入。7.x 用 `config.font_replacement_map` 实现同样效果：在 `language_callbacks["chinese"]` 中为每个原字体名写入 `(原字体名, bold, italic) -> (中文字体路径, False, False)`（bold / italic 覆盖 `False / True / None` 组合），在 `language_callbacks[None]` 中删除这些键。`English` 按钮的例外不能用 `FontGroup` 绕开（`get_font()` 层替换会命中其输出），改为把原 UI 字体另存一份不在替换表中的路径（如 `tl/chinese/fonts/OriginalEnglish.ttf`）并显式指定给该按钮；`中文` 按钮仍显式指定中文字体路径。7.x 的 `.rpyc` 必须用该游戏自带的 Ren'Py 7 编译器生成（命令 `<game>.exe <basedir> compile`），不能复用 8.x 字节码。

### 4.3 CJK 字体行高与布局

CJK 字体的 `ascent + descent` 通常大于西文（常见 CJK 字体约 1.2–1.44em，西文展示字体常见 1.0–1.2em），直接使用会让每个文本控件变高，垂直堆叠的行距变大、底部按钮碰撞。处理方式：用 `fontTools` 复制选用字体，按角色调整纵向度量，使行高比例与所替代的原字体一致：

- 修改 `hhea.ascent / descent / lineGap=0`、`OS/2.sTypoAscender / sTypoDescender / sTypoLineGap=0`、`OS/2.usWinAscent / usWinDescent`，并清 `OS/2.fsSelection` 的 bit7（`USE_TYPO_METRICS`）。
- 度量以 `head.unitsPerEm` 换算：`ascent = round(upem × 原字体上升比例)`，`descent` 同理。示例：某原文界面字体度量换算为 1.197em → `997 / 200`（upem 1000）；某原文字体为 1.000em → `880 / 120`。
- 约束：ascender 不低于字形最高点、descender 不低于最低点（常见中文印刷体墨迹上缘约 0.85–0.90em、下缘约 −0.10～−0.15em，按所选字体实测），否则会裁字或行间重叠。
- 每个原文角色各生成一个派生字体变体（例如可变字体先实例化到合适的 `wght`，再套用该角色的纵向比例），分别作为 `font_name_map` 里对应原字体的映射目标（UI 与正文各自指向本角色的中文字体变体）；`zz_language.rpy` 里 `中文` 按钮的 `text_font` 使用 UI 中文字体变体，`English` 按钮的 `_en_label_font` 使用 UI 原字体。
- 原字体与样式的归属可在运行时确认：切到 `None` 并完成 style 构建后，遍历 `renpy.style.styles`（tuple 键取 `k[0]`）并读取 `renpy.style.get_style(name).font`。在启动期 `change_language` 回调中途读取时，可能尚未完成构建而得到默认字体。

## 5. 插值与默认名

- `[var]` 直出；`[var!t]` 对变量值查翻译表。
- 玩家名是普通字符串（如变量 `p` / `name`）时，正文中的 `[p]` / `[name]` 写作 `[p!t]` / `[name!t]`，既显示本地化默认名，也保留玩家自定义值；`Character("[p]")` 的 namebox 走 say name 通道，按原样即可。
- `text "[n]"` 这类纯插值标题：`substitute()` 发生在 `translate_string()` 之后，翻译表查不到，需要单独补 `old "[n]" / new "<译名>"`。
- `Character("Name")` 的显示名、`renpy.input` 的提示与默认名不进模板，手动加入 `strings:`。
- **预填默认名（default name）必须随语言同步**：若脚本用 `default persistent.mcname = "Sam"` 与 `renpy.input("What's your name?", default=persistent.mcname)` 预填玩家名，且对话用 `Character("[persistent.mcname]")` 直出，只翻输入提示词不够——玩家直接回车会把英文默认名写回 `persistent.mcname`，此后 `[persistent.mcname]` 永远显示英文，字符串表也管不到变量值。实践方法：
  1. 查清默认名的英文初值、`renpy.input` 的 `default` 参数与所有 `[persistent.<name>]` 引用点，确定对应的中文默认名；
  2. 在 `language_callbacks["chinese"]` / `[None]` 中双向同步：仅当 `persistent.<name>` 等于英文默认名或对应中文默认名时才切换，玩家自定义的名字一律不动；
  3. 同时 hook `renpy.input`（`init 999 python`）：中文模式下除 `renpy.translate_string(prompt, "chinese")` 外，把 `default`（位置参数或关键字参数）中的英文默认名替换为中文默认名，兜住回调时序；
  4. 设置页展示玩家名的自定义标签同样随语言切换前后缀（如 `Name: ` → `名字：`）。
  5. **输入框内实时切换语言**：玩家若忘记在主菜单开启中文，往往进入游戏后遇到第一个 `renpy.input()` 提示才切语言，且不会返回主菜单。`renpy.input()` 在调用时把 `prompt` 与 `_widget_properties["input"]["default"]` 冻结成快照，语言切换不会刷新它们，会出现「英文模式下残留中文 prompt / 默认名渲染成方框」或「中文模式下残留英文 Sam」。处理：用 `init offset = 1` 覆盖 `screen input(prompt)`，复制原版布局但把提示改为按当前语言动态取值的函数（中文模式 `renpy.translate_string(prompt, "chinese")`，英文模式原样返回），**不要**在 hook 里提前把 `prompt` 翻成中文；在 `language_callbacks["chinese"]` / `[None]` 中同步 `persistent.<name>` 后，若 `renpy.display.screen.get_screen("input")` 存在，一并更新其 `widget_properties["input"]["default"]`，并在当前 `Input` widget 的内容仍等于默认名时调用 `update_text(new_default, True)` 刷新显示（玩家已键入的自定义名不得覆盖）。验收时以「英文进入 → 输入框切中文 → 直接回车 → 对话显示中文名」「中文进入 → 输入框切英文 → 无方框」「改成自定义名后往返切换语言」三条路径分别检查。
- 角色译名通过 `!t` 或字符串表随语言切换，玩家重命名角色后仍显示自定义值。
- **硬编码角色名的中文化（语言特供版常见）**：正文已中文化但角色名仍为英文时，名字常同时出现在 `Character("Name")`、`Contact(name="Name")`、`contacts.get("Name")` 字典键、`if winner.name == "Name"` 逻辑比较与中文正文字符串里。`strings:` 表管不到这些字面量；运行时改 `Character.name` 也不可靠（会破坏与 `BrawlerPlayer.name` 等外部字符串的逻辑比较）。实践方法：
  1. 从 `define ... = Character("<Name>", ...)` 提取全量显示名，建立全书一致的中文对照表（含身份称谓类角色）；
  2. 解包脚本 `.rpy`，只替换显示文本与同步替换查找键（`name = "X"` 与 `contacts.get("X")` 必须成对改，否则电话/联系人失效），排除资源路径、代码标识符、其他语言目录与英文全名短语（如 `Dwane Marshall`、`Michael Whitford`），并清理中文正文里名字两侧多余空格；
  3. 检查所有 `== <char>.name` 之类的逻辑比较，同步改为对照表译名；动态显示 `[player.name]` / `[winner.name]` 可改为 `[...!t]` 并在 `strings:` 补 `old "<Name>" / new "<译名>"`；
  4. 用游戏自带编译器重编译改动的 `.rpy` 生成 `.rpyc`，与 `.rpy` 成对放进补丁覆盖原版同名脚本。验收重点走电话联系人、格斗胜负判定、回放默认名等依赖名字匹配的流程。
  5. **增量改动以已交付补丁为基线**：补丁若已覆盖过某些脚本（如汉化默认名、回放名），后续角色名替换必须从上一版补丁的脚本出发，不能从原版归档重新生成覆盖，否则会回退既有汉化。同时检查按「角色名 + 属性名」拼接字典键的提示机制（如 `wt_mapper["%s_Affection" % char.name]`）：角色名汉化后须同步扩充映射表键，并用 `renpy.translate_string(variable)` 汉化提示标签（如 `Affection`→`好感`），否则好感度提示会掉回英文且数值恒为 0。
  6. **全名与中文排版空格**：只替换 `Character` 显示名清单里的「名」会把正文里的 `Samantha Baker` 之类全名变成「萨曼莎 Baker」。替换后须扫描「中文名 + 空格 + 英文词」，把姓氏一并译出并用间隔号连接（`萨曼莎·贝克`）；同时清理中文正文里 `[mc]` / `[fr]` 等插值与中文字符之间的多余空格，但保留与英文相邻的空格（如 `[mc] Longwood`），也不要全局删除 `VIP 区` 这类外文缩写与中文间的空格。

## 6. 打包形态

- 补丁只含 `tl/<LANG>/`：`.rpy`、`.rpyc`、字体、中文按钮图与需要的许可/声明文件。
- 需要覆盖原版同名脚本里的默认名或语言硬编码时，用 `zz_` 前缀归档（归档按文件名降序加载；松散 `.rpy` 优先于归档内 `.rpyc`）。
- 纯 tl-only 补丁：删除即还原原版。更新补丁时旧版另存备份目录。
