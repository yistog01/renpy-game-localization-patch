---
name: renpy-game-localization-patch
description: |
  把 Ren'Py 游戏的界面与引擎文字本地化为中文，并打包成单一 tl-only 补丁 RPA。
  覆盖主菜单、设置、存档页、快捷菜单、无障碍、确认框/云同步/报错界面、关于/帮助/致谢
  与游戏自定义信息菜单，按固定话术表映射；含语言切换、中文字体与默认名处理。
  对话与叙事内容的翻译不在本 Skill 范围内。
---

# Ren'Py 游戏本地化补丁制作

**范围**：UI / 引擎 / 信息菜单文字 + 语言切换 + 中文字体 + 默认名，产出可直接放进原版 `game/` 的单一 `tl/<LANG>/` 补丁 RPA。对话与叙事内容翻译另行处理。

## 硬性规则

1. **先复制再动**：拿到原版（目录或压缩包）先复制 / 解压到 `work/<工程>/`；解包、反编译、编译、运行、装补丁、验证只在副本做，原版零写入。
2. **保留 `.rpyc` 成对**：改 `.rpy` 后用游戏自带 exe 重新编译，`.rpy` / `.rpyc` 成对交付。
3. **只做翻译，不增不改**：原版快捷菜单有几项就只译几项，图标按钮原样保留。除语言切换框外不新增 `screen`，不替换 `config.overlay_screens`，不覆盖原版 `screens.rpyc` 写死中文。全局串兼作别处按钮时，不为单个选项全局改译。
4. **语言级隔离**：字体、样式、覆盖都写在 `tl/<LANG>/` 内，切回原语言与原版一致；不在 screen 里写无条件中文字面量。
5. **固定话术由 AI 直接查表**：引擎与通用界面串按 [术语标准](references/renpy-common-ui-zh.md) 直接改 `strings:`，不送翻译模型。
6. **语言名用自身文字**：`English` / `中文` / `日本語` 各用本语言书写，只译 `Language` 标签。
7. **自己验收**：显示层必须启动原版副本 + 补丁并截图核对。

## 流程

0. **认识引擎**：目录、`.rpy`/`.rpyc`、`game/tl/<LANG>/`、RPA-3.0、`translate <LANG> strings:` 与 label+MD5 对话块。机制细节见 [引擎机制](references/engine-mechanics.md)。
1. **复制、解包、反编译**：复制到 `work/`；`scripts/rpa.py` 列清单、解 `archive.rpa`；无 `.rpy` 时反编译 `.rpyc`；用 `scripts/strip_scripts_from_rpa.py` 生成纯资源 rpa，保证翻译标识符对齐；`--lint` 无重复定义。
2. **提取与画像**：`<exe> <proj> translate chinese` 生成模板；`scripts/scan_untranslatable.py` 扫 `_()` 之外的串（角色名、裸 `text`/`textbutton`、`renpy.input`、`renpy.notify`）；grep 自定义信息菜单；产出游戏画像与术语表供内容翻译参照。
3. **本地化 UI**：按 [术语标准](references/renpy-common-ui-zh.md) §1–§8 逐条改 `strings:` 的 `new` 行（不动 `old`、不动对话块）；措辞按 [文案风格](references/ui-style-guide.md)；语言切换与中文字体写进 `tl/<LANG>/zz_language.rpy` 与 `zz_font.rpy`；插值与默认名按 [引擎机制](references/engine-mechanics.md)。
4. **编译、验收、打包**：`<exe> <proj> compile`，确认 `.rpy`/`.rpyc` 成对、无 `errors.txt`；干净副本装补丁按术语标准 §9 逐页截图；打包单一补丁：
   `python scripts/rpa.py pack <stage> <out.rpa> --key 0x42424242`
   需覆盖原版同名脚本时以 `zz_` 前缀归档优先覆盖。交付补丁路径、内容清单、SHA256、安装方式与验收结论。

## 参考

- [术语标准](references/renpy-common-ui-zh.md)：跨游戏固定中文话术（§1–§8）与统一检测流程（§9）。
- [文案风格](references/ui-style-guide.md)：语气、标点与标记保留规则。
- [引擎机制](references/engine-mechanics.md)：语言机制、字体全量 sweep、插值 `!t`、归档标识符对齐、常见文件位置。
- [踩坑记录](references/pitfalls.md)：跨项目真实故障的现象、原因与正解。

## 脚本

`scripts/rpa.py`（RPA-3.0 list/unpack/pack）· `strip_scripts_from_rpa.py` · `scan_untranslatable.py` · `extract_entries.py` / `apply_translations.py` · `lint_translation.py` · `verify_alignment.py` · `snap.py`（全屏截图验收）
