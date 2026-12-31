# Ren'Py 游戏本地化补丁制作 Skill

[English](README.md) · [中文](README.zh-CN.md) · [致谢与来源](CREDITS.md) · [更新日志](CHANGELOG.zh-CN.md)

面向 Ren'Py 游戏的 **UI / 界面本地化**中文教程与可执行工作流（汉化到中文），同时面向人类读者与执行任务的 AI 智能体。覆盖引擎层、界面层、游戏自定义信息菜单文字，以及以图片形式呈现的界面文字（菜单按钮、标题卡、存档占位等），产出可直接放进原版 `game/` 的单一 `tl/<LANG>/` 补丁归档。对话与叙事内容翻译不在本 Skill 范围内。

**核心特点**：引擎自带、跨游戏统一的界面文字属于**功能本地化**，按固定话术表由 AI 直接查表改 `translate <LANG> strings:`，不交给翻译模型；所有改动语言级隔离，切回原语言与原版完全一致。

## 安装方式

### 方式一：克隆并复制 skill 目录（推荐）

```bash
git clone https://github.com/yistog01/renpy-game-localization-patch.git
cp -r renpy-game-localization-patch/skill ~/.workbuddy/skills/renpy-game-localization-patch
```

入口为 `skill/SKILL.md`，`references/` 与 `scripts/` 与它同级，无需构建。

### 方式二：下载带日期的发布包

打开 [Releases](https://github.com/yistog01/renpy-game-localization-patch/releases)，下载最新的 `renpy-game-localization-patch-YYYY-MM-DD.zip`，解压到智能体的 skills 目录，使顶层出现 `renpy-game-localization-patch/SKILL.md`。

让智能体自行安装或更新可参照 [AGENT_INSTALL.md](AGENT_INSTALL.md)。

## 仓库结构

```
README.md / README.zh-CN.md   项目说明（英 / 中）
AGENT_INSTALL.md              面向 AI 智能体的安装与更新步骤
CHANGELOG.md / .zh-CN.md      按发布日记录的更新日志
LICENSE                       MIT
NOTICE                        第三方归属与许可边界
CREDITS.md                    方法来源
skill/
  SKILL.md                    Skill 入口（零、认识引擎 → 一、工作流程 → 二、工作原则 → 三、分步详解 → 四、参考资料）
  references/
    renpy-common-ui-zh.md     附录：固定中文话术与执行规则（§1-§9）
    ui-style-guide.md         主导：以功能为导向的文案翻译原则与风格
    typography-fidelity.md    文本呈现保真：以原文为准的字体选择、字重匹配、行高 / 空格 / 下划线排布与验收
    image-localization.md     图片呈现保真：图片内界面文字的盘点、擦除、叠字、规格统一与验收
    attribution.md            按需加载：署名询问、公开补丁默认署名逻辑与中英模板（含链接式许可）
    engine-mechanics.md       语言机制、字体映射（Ren'Py 8 / 7）与 CJK 度量、插值与默认名、归档标识符
    pitfalls.md               其他问题（现象 / 成因 / 处理）
  scripts/
    rpa.py                    RPA-3.0 list / unpack / pack
    strip_scripts_from_rpa.py 生成纯资源归档，保证翻译标识符对齐
    scan_untranslatable.py    扫描引擎抓不到的文本
    extract_entries.py        精确抽取待译条目
    apply_translations.py     精确回填译文
    lint_translation.py       翻译文件语法校验
    verify_alignment.py       源锚定 / markup 对齐校验
    snap.py                   全屏截图（GUI 验收）
```

## Skill 内容概览

`references/renpy-common-ui-zh.md` 按「大框架 → 具体层级 → 外围菜单 → 游戏自定义」组织，每个词条只写一条正向译法：

| 章节 | 覆盖范围 |
|---|---|
| §1 | 主菜单 / 导航栏 |
| §2 | 设置界面 |
| §3 | 存档页面（时间格式、分页与槽位、通用词） |
| §4 | 关于 / 帮助 / 致谢 |
| §5 | 快捷菜单（含「快进 vs 跳过」处理） |
| §6 | 无障碍菜单 |
| §7 | 确认框、云同步、报错界面 |
| §8 | 游戏自定义信息菜单（档案 / 好感度 / 路线 / 画廊） |
| §9 | 统一检测流程与 GUI 验收顺序 |

### 简要流程

1. **工程准备**：先读 `engine-mechanics.md`，再复制原版到工作目录并解包/反编译、定位语言切换机制；之后所有操作只在副本进行。
2. **界面文本本地化**：`<exe> <proj> translate chinese` 生成模板；先读 `ui-style-guide.md`（主导）按功能导向定总体文案风格与措辞，再查附录 `renpy-common-ui-zh.md` 的固定中文话术并逐条改 `strings:` 的 `new` 行；补角色显示名、输入默认值与语言切换按钮（语言特供版直接本地化默认路径）；用 `scan_untranslatable.py` 补上 `_()` 之外可能未被包覆盖的内容。
3. **具体内容翻译**：留给另行处理（不在本 Skill 范围内）。
4. **视觉风格保真**：对引擎渲染的文字，选与原作风格相符的中文字体、派生度量对齐的字体并用引擎字体映射整体切换（中文模式全部用中文字体，仅 `English` 按钮保留原英文字体；英文模式全部用原字体，仅 `中文` 按钮用中文字体）；对以图片形式呈现的界面文字，只替换原文字像素并按原图墨迹、版式与状态重做；`compile` 并确认 `.rpy`/`.rpyc` 成对、无 `errors.txt`；在干净原版副本装补丁逐页 GUI 截图验收。
5. **署名与交付**：`python scripts/rpa.py pack <stage> <out.rpa> --key 0x42424242` 打包单一补丁；验收后按需询问署名，需要时加载 `references/attribution.md` 的默认模板；交付路径、清单、SHA256、安装方式与验收清单。

详见 `skill/SKILL.md`。

## 开源协议与致谢

本仓库原创内容采用 [MIT License](LICENSE)。方法论最初来源于 **Moskys** 的 Ren'Py 翻译教程（中文译者 **尼特**，《Renpy游戏翻译教程 V2.0》）。该教程未附明示开源许可证，因此本仓库不转载教程正文，仅致谢并记录方法脉络；Ren'Py 引擎（MIT）与 UnRen 的归属和许可边界详见 [NOTICE](NOTICE) 与 [CREDITS.md](CREDITS.md)。
