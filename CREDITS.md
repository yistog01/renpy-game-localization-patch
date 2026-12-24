# 致谢与来源说明 / Credits & Provenance

[中文](#中文) · [English](#english)

## 中文

### 方法源头

本 Skill 的方法论最初来源于 **Moskys** 的 Ren'Py 游戏翻译教程（西班牙语原作，2020 年 12 月第一版、2021 年修订），以及 **尼特** 的中文译本 **《Renpy游戏翻译教程 V2.0》**。

- 原作者：Moskys；中文译者：尼特
- 教程正文未附明示开源许可证，因此本仓库**不转载、不打包教程原文**，仅致谢并记录继承自该教程的方法脉络；本仓库原创部分以 MIT 协议开放（见 `LICENSE`，许可范围见 `NOTICE`）。

### 继承自该教程的方法脉络

| 教程章节 | 本 Skill 中的对应实现 |
|---|---|
| §1 目录结构、`.rpy`/`.rpyc` 与 AST、原则「不删原 `.rpyc`」 | `skill/references/engine-mechanics.md` §1、`SKILL.md` 硬性规则 2 |
| §1.4 UnRen 解包 `.rpa` / 反编译 `.rpyc` | `SKILL.md` 流程 1、`scripts/rpa.py`、`scripts/strip_scripts_from_rpa.py` |
| §2.1 `<exe> <proj> translate chinese` 生成 `game/tl/chinese/` | `SKILL.md` 流程 1–2 |
| §2.2 对话块 `label + MD5` 与 `translate <LANG> strings:` 的 `old/new` | `engine-mechanics.md` §3、`scripts/extract_entries.py`、`scripts/apply_translations.py` |
| §2.3 引擎抓不到的 `Character("…")` / `text` / `textbutton` / `renpy.input` 等 | `scripts/scan_untranslatable.py` |
| §2.6 语言切换、语言名用自身文字、`config.default_language` | `engine-mechanics.md` §4、`renpy-common-ui-zh.md` §2 |
| §3.1 `errors.txt` / `traceback.txt` 与报错界面 | `renpy-common-ui-zh.md` §7.3 |
| §3.3 字体缺失与 `style` / 语言级覆盖 | `engine-mechanics.md` §4 |
| §3.4 图片内文字按 `tl/<LANG>/` 同名路径覆盖 | `engine-mechanics.md` §6 |
| §3.6 插值 `[var!t]` 与 `Character("[name]")` 名称显示 | `engine-mechanics.md` §5、`renpy-common-ui-zh.md` §8 |
| §4 补丁结构与 `init offset = 1` 复制设置界面 | `engine-mechanics.md` §4、`zz_language.rpy` 做法 |
| §4.2 纯 tl-only 补丁（删除即还原原版） | `engine-mechanics.md` §6 |

在此基础上新增：跨游戏固定中文话术标准、按 UI 层级组织的术语表、确认框/报错界面/存档时间分页的标准化、GUI 逐项验收清单，以及按发布日发布的脚本。

### 关联的外部资源

| 名称 | 用途 | 许可 / 分发 |
|---|---|---|
| [Ren'Py 引擎](https://github.com/renpy/renpy) / [文档](https://www.renpy.org/) | 运行时、翻译格式、RPA-3.0 规范、引擎 UI 原文 | MIT；仅作运行时与格式参照，不随仓库分发 |
| UnRen | `.rpa` 解包 / `.rpyc` 反编译 | 社区工具；工作流引用，不随仓库分发 |

`skill/scripts/` 与 `scripts/` 下的 Python 脚本均为本仓库原创，仅依赖 Python 标准库，按 `LICENSE`（MIT）发布。

---

## English

### Origin of the method

This skill originated from the Ren'Py game translation tutorial by **Moskys**
(original Spanish edition, Dec 2020; revised 2021), in the Chinese translation
by **尼特 (Ni Te)** titled *Renpy游戏翻译教程 V2.0*.

- Original author: Moskys; Chinese translation: 尼特
- The tutorial carries no explicit open-source license. This repository
  therefore does **not** copy or redistribute the tutorial text; it credits
  the source and records the workflow concepts derived from it. Original
  material in this repository is released under MIT (see `LICENSE`; scope in
  `NOTICE`).

### Derived concepts

`.rpy`/`.rpyc` and AST preservation; `.rpa` unpacking and `.rpyc`
decompilation; `translate <LANG> strings:` and `label + MD5` dialogue blocks;
detecting strings missed by the engine (`Character("…")`, `text`, `textbutton`,
`renpy.input`); language switching and `config.default_language`; `errors.txt`
/ `traceback.txt` and the engine error screen; font/style overrides;
`tl/<LANG>/` image overrides; `[var!t]` interpolation; and tl-only patches with
`init offset = 1` preferences copies. The table above maps each tutorial
section to its implementation here.

### Linked external resources

| Resource | Role | License / distribution |
|---|---|---|
| [Ren'Py engine](https://github.com/renpy/renpy) / [docs](https://www.renpy.org/) | Runtime, translation format, RPA-3.0 spec, engine UI source strings | MIT; reference only, not bundled |
| UnRen | `.rpa` unpack / `.rpyc` decompile | Community tool; referenced, not bundled |

All Python scripts under `skill/scripts/` and `scripts/` are original to this
repository, depend only on the Python standard library, and are licensed under
MIT.
