# Ren'Py 游戏本地化补丁制作 Skill

[English](README.md) · [中文](README.zh-CN.md) · [致谢与来源](CREDITS.md) · [更新日志](CHANGELOG.zh-CN.md)

面向 AI 的 Ren'Py 游戏 **UI / 界面本地化**执行工作流（汉化到中文）。覆盖引擎层、界面层与游戏自定义信息菜单文字，产出可直接放进原版 `game/` 的单一 `tl/<LANG>/` 补丁归档。对话与叙事内容翻译不在本 Skill 范围内。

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
  SKILL.md                    Skill 入口（流程 + 硬性规则）
  references/
    renpy-common-ui-zh.md     固定中文话术标准（§1-§9）
    ui-style-guide.md         UI 文案风格基线
    engine-mechanics.md       语言机制、字体 sweep、插值、归档标识符
    pitfalls.md               跨项目踩坑记录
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

1. **复制原版到工作目录**，之后所有操作只在副本进行，原版零写入。
2. `<exe> <proj> translate chinese` 生成 `game/tl/chinese/` 模板。
3. 按话术标准逐条改 `strings:` 的 `new` 行；补角色显示名、输入默认值、语言切换与中文字体。
4. `<exe> <proj> compile`，确认 `.rpy`/`.rpyc` 成对、无 `errors.txt`。
5. 干净原版副本 + 补丁启动，逐页 GUI 截图验收。
6. `python scripts/rpa.py pack <stage> <out.rpa> --key 0x42424242`，交付单一补丁。

详见 `skill/SKILL.md`。

## 开源协议与致谢

本仓库原创内容采用 [MIT License](LICENSE)。方法论最初来源于 **Moskys** 的 Ren'Py 翻译教程（中文译者 **尼特**，《Renpy游戏翻译教程 V2.0》）。该教程未附明示开源许可证，因此本仓库不转载教程正文，仅致谢并记录方法脉络；Ren'Py 引擎（MIT）与 UnRen 的归属和许可边界详见 [NOTICE](NOTICE) 与 [CREDITS.md](CREDITS.md)。
