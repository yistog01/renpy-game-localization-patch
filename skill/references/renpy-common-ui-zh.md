# Ren'Py 通用 UI 固定中文话术（跨游戏统一标准）

> **中心思想**：引擎自带、跨游戏统一的界面属于**功能本地化（localization）**。判断依据是「这个控件在中文语境下起什么作用」；标准答案全在本文件里。
>
> 由此推出三条执行纪律：
> 1. **UI / 引擎层字符串由 AI 直接按本文件固定话术映射**，查标准表 → 改 `strings:` 块，翻译模型只处理具体内容（对话、叙事）。
> 2. **流程顺序**：先做 UI 规整化（本地化 + 统一 + 字体/语言等显示修复）→ 再做内容翻译。UI 部分做完本身构成可交付、可验证的补丁。
> 3. **翻译引擎用于真正的内容**：对话、旁白、角色文本、游戏自写的剧情提示。功能固定的字符串一律查表用固定中文。

**用途**：每个新项目本地化 UI 字符串时按表映射，并对 `tl/<LANG>/*.rpy` 的 `strings:` 块做一次统一核对。

**核心原则**：**按控件功能映射固定中文。** 同一个功能在不同游戏里叫法不一（Start / New Game / Begin；Preferences / Options / Settings / Config / Performance；History / Log / Record），中文落到同一个词。

> 判定方法：看字符串在 `screens.rpy` / 引擎 common 里挂在哪个 screen、哪个 action 上（`ShowMenu("preferences")` → 设置；`Function(history)` → 历史；`FileLoad` → 读取）。

**章节顺序**：§1 主菜单导航栏 → §2 设置界面 → §3 存档页面 → §4 关于/帮助/致谢 → §5 快捷菜单 → §6 无障碍菜单 → §7 提示框/云同步/报错 → §8 游戏自定义 → §9 检测流程。从大框架向小具体层级、再向游戏外围菜单、最后向游戏内部自定义。

---

## 1. 主菜单 / 导航栏（统一固定词）

| 功能 | 原文可能写法 | 固定中文 |
|---|---|---|
| 开始 | Start / New Game / Begin / Play | **开始** |
| 读档 | Load / Load Game | **读取** |
| 继续 | Continue | **继续**（语义为"接着上次进度"时） |
| 设置 | Preferences / Options / Settings / Config / Performance / Settings Menu | **设置** |
| 关于 | About / About Us | 关于 |
| 致谢 | Credits / CREDITS（若单独） | **致谢**（制作人员名单页标题也用「致谢」） |
| 帮助 | Help / How to Play | 帮助 |
| 退出 | Quit / Exit / Quit Game | 退出 |
| 返回 | Return | **返回**（确认按钮 / 返回上一级） |
| 主菜单 | Main Menu | 主菜单 |
| 结束回放 | End Replay | 结束回放 |

> 铁律 1：主菜单上任何设置入口一律译「**设置**」。
> 铁律 2：**读取 vs 继续按 action 判定**：`Continue` 接着上次进度 → 译「继续」；只有一个入口且绑定 `FileLoad` → 译「读取」。

## 2. 设置界面各选项（Preferences / Options）

| 功能 | 原文 | 固定中文 |
|---|---|---|
| 显示 | Display | 显示 |
| 窗口 | Window | 窗口 |
| 全屏 | Fullscreen | 全屏 |
| 回滚侧 | Rollback Side | **回滚侧** |
| 禁用 | Disable / Disabled | 禁用 |
| 左侧 | Left | 左侧 |
| 右侧 | Right | 右侧 |
| 跳过（设置界面分组标签） | Skip | 跳过（见 §5） |
| 跳过未读文本 | Unseen Text / Skip Unseen Text | 未读文本 |
| 转场效果 | Transitions | 转场效果 |
| 文本速度 | Text Speed | 文本速度 |
| 自动播放间隔 | Auto-Forward Time | 自动播放间隔 |
| 文本大小 | Text Size | 文本大小 |
| 文本框不透明度 | Textbox Opacity | 文本框不透明度 |
| 音乐音量 | Music Volume | 音乐音量 |
| 音效音量 | Sound Volume | 音效音量 |
| 语音音量 | Voice Volume | 语音音量 |
| 主音量 | Main Volume | 主音量 |
| 全部静音 | Mute All / mute all | 全部静音 |
| 恢复默认 | Set to Default / Set to default | **恢复默认** |
| 语言 | Language | 语言 |
| 选项之后 | After Choices / Skip After Choices | 选项之后 |
| 跳过转场 | Skip Transitions / Transitions | 转场效果 |

> Skip（跳过）一组通常有 3 个子项：未读文本 / 选项之后 / 转场效果。`Rollback Side` 下面配套 禁用 / 左侧 / 右侧。

## 3. 存档页面（引擎 `00gui.rpy`、`00action_file.rpy`）

### 3.1 存档时间格式

存档槽的日期时间由 `FileTime(slot, format=_("{#file_time}%A, %B %d %Y, %H:%M"), ...)` 渲染；引擎 `renpy/common/00action_file.rpy` 的 `_strftime()` 用 `__()` 把 `%A/%a` 替换成 `translate_string` 后的星期名、`%B/%b` 替换成月份名，其余交给 `time.strftime`。通过 `strings:` 表重排格式串即可：

| 原文 old | 固定中文 new | 显示效果 |
|---|---|---|
| `{#file_time}%A, %B %d %Y, %H:%M` | `{#file_time}%Y年%m月%d日 %A %H:%M` | `2026年12月23日 周三 22:08` |
| `%b %d, %H:%M` | `%m月%d日 %H:%M` | `12月23日 22:08` |

- 保留 `{#file_time}` 注释前缀；`%A` 输出星期名依赖 `{#weekday}Monday`→周一 等 7 条译文，`%B` 依赖 `{#month}January`→一月 等 12 条译文，先确认它们在 `common.rpy` 里已译。
- 按中文阅读顺序排列日期，`%H:%M` 保持半角冒号。
- 复核：读档/存档页槽位日期形如「2026年12月23日 周三 22:08」。

### 3.2 存档分页与槽位

| 原文 | 固定中文 |
|---|---|
| `Page {}` | 第{}页 |
| `File page [text]` | 第[text]存档页 |
| `File page auto` / `File page quick` | 自动存档 / 快速存档 |
| `Next file page.` / `Previous file page.` | 下一存档页。 / 上一存档页。 |
| `{#auto_page}A` / `{#quick_page}Q` | 自动 / 快速 |
| Empty Slot. / empty slot | 空存档位。 / 空存档位 |
| Save slot %s: [text] / Load slot %s: [text] / Delete slot [text] | 保存存档 %s： [text] / 读取存档 %s： [text] / 删除存档 [text] |
| Automatic saves / Quick saves | 自动存档 / 快速存档 |
| Quick save complete. / Quick save. / Quick load. | 快速保存完成。 / 快速保存。 / 快速读取。 |

### 3.3 存档界面通用词

Save Name→存档命名；Auto Save→自动存档；Quick Save→快速存档（短按钮位用「快存」）；Upload→上传；Download→下载；Enable/Enabled→启用；Disable/Disabled→禁用；Cloud→云端。

这些串多数在 `common.rpy` 模板里已带 `old` 行（只需填 `new`）；`\n` 转义、`%s`、`[text]`、`{a=...}{/a}` 标签原样保留。

## 4. 关于 / 帮助 / 致谢界面

About 页译界面标签与框架词；人名、游戏名、版本值、赞助名单保留原文。

| 界面标签（译） | 具体内容（保留原文） |
|---|---|
| `Version [config.version!t]\n` → `版本 [config.version!t]\n` | 版本号数字、游戏名 |
| `Created by {a=...}作者名{/a}` → `由{a=...}作者名{/a}为您呈现` | 作者 / 工作室名 |
| `Huge Thanks to:` → `特别鸣谢：`；`Huge Thanks to my {b}... Patrons:{/b}` → `非常感谢我的{b}...级别赞助者们：{/b}` | 赞助者名单里的人名 |
| `CREDITS` → `致谢` | — |
| `Made with {a=...}Ren'Py{/a} [renpy.version_only].\n\n[renpy.license!t]` → `使用{a=...}Ren'Py{/a} [renpy.version_only]制作。\n\n[renpy.license!t]` | `[renpy.license!t]`、版权句 |
| `{a=...}...{/a}` 链接标签原样，只译包裹的文字 | 邮箱 / 网址 / ID / 人名 |

- **Help 按固定词统一**：`Left click`→鼠标左键、`Right click`→鼠标右键、`Mouse wheel`→鼠标滚轮、`Enter`→回车、`Space`→空格、`Arrow keys`→方向键、`Esc`→Esc、`Return`→返回、`Skip`→快进、`Rollback`→回滚。
  - **并列按键保持原文分隔符**：原文用 `/` 并列，译文也用 `/`。
  - **`\n` 写成单个反斜杠**：原文 `"Mouse Wheel Up\nClick Rollback Side"` 的换行转义在译文 rpy 字符串里同样写 `\n`。批量翻译后执行 `grep -rn '\\\\n' tl/<LANG>/*.rpy`，有命中就修回 `\n`。
- **制作人员 / Credits 页**：标题词用「致谢」或「制作」，人名、工作室名保留原文。

## 5. 快捷菜单（对话框下方 / 游戏内左下角）

| 功能 | 原文可能写法 | 固定中文 |
|---|---|---|
| 历史 | History / Log / Record / Hist | 历史 |
| 回退 | Back | **回退** |
| 保存 | Save | 保存 |
| 读取 | Load | 读取 |
| 快存 | Q.Save / Quick Save / Q.S / QS | **快存** |
| 快读 | Q.Load / Quick Load / Q.L / QL | **快读** |
| 设置 | Prefs / Preferences / Options / Settings | 设置 |
| 快进（快捷菜单） | Skip / Fast Forward（`quick_menu`） | **快进** |
| 快进中 | Skipping | **快进中** |
| 自动 | Auto / Auto-Advance | 自动 |
| 回滚 | Rollback | 回滚 |
| 状态 | Stats / Status | 状态 |

> **Quick Menu 固定译「快捷菜单」**。很多游戏在自己的 `.rpy` 里重写 `screen quick_menu()`，用 `_("Hist")` `_("Q.S")` `_("Q.L")` 这类短串，译文按上表对齐，逐文件核对。
> **快进 vs 跳过**：strings 表统一 `Skip → 快进`、`Skipping → 快进中`；设置界面 `Skip` 分组标签由已有的 `zz_language.rpy`（`init offset = 1` 版 `screen preferences()`）里的 `label _cn_skip_prefs_label()` 按语言返回「跳过」/ "Skip"（`init 999 python:` 定义）。原版设置界面没有该行时，按 strings 表「快进」。

## 6. 无障碍菜单（Shift+A，引擎 `00accessibility.rpy`，绝大多数游戏未改）

以本表为准：

| 原文 | 固定中文 |
|---|---|
| Font Override | 字体覆盖 |
| Default | 默认 |
| DejaVu Sans | DejaVu Sans |
| Opendyslexic | Opendyslexic |
| Text Size Scaling | 字号缩放 |
| Reset | 重置 |
| Line Spacing Scaling | 行距缩放 |
| High Contrast Text | 高对比度文本 |
| Enable | 启用 |
| Disable | 禁用 |
| Self-Voicing | 机器朗读 |
| Off | 关闭 |
| Text-to-speech | 语音合成 |
| Clipboard | 剪切板 |
| Debug | 调试 |
| Voice Volume | 语音音量 |
| Self-Voicing Volume Drop | 自动朗读音量降低 |
| Return | 返回 |

- 该菜单在 `renpy/common/00accessibility.rpy` 里是 `_("...")` 包裹的原料串，走 `translate <LANG> strings:` 补；出现方框时按 `references/engine-mechanics.md` 的字体全量 sweep 机制处理字体覆盖。

## 7. 提示框、云同步及报错菜单（引擎 common，全游戏通用）

按提示语风格：机械、去第二人称、术语统一（剪贴板、磁盘、BBCode、回滚）。

### 7.1 确认框与通用提示

> **提示语风格铁律：机械、去第二人称。** 所有确认框统一「确定要…吗？」。

| 原文 | 固定中文 |
|---|---|
| Are you sure? | 确定吗？ |
| Are you sure you want to delete this save? | 确定要删除这个存档吗？ |
| Are you sure you want to overwrite your save? | 确定要覆盖这个存档吗？ |
| Are you sure you want to quit? | 确定要退出游戏吗？ |
| Are you sure you want to return to the main menu?\nThis will lose unsaved progress. | 确定要返回主菜单吗？\n当前未保存的进度将会丢失。 |
| Are you sure you want to continue where you left off? | 确定要从上次离开的地方继续吗？ |
| Are you sure you want to end the replay? | 确定要结束回放吗？ |
| Are you sure you want to begin skipping? | 确定要开始快进吗？ |
| Are you sure you want to skip to the next choice? | 确定要快进到下个选项吗？ |
| Are you sure you want to skip unseen dialogue to the next choice? | 确定要跳过未读对话，直接快进到下个选项吗？ |
| Loading will lose unsaved progress.\nAre you sure you want to do this? | 加载将失去当前未保存的进度。\n确定要继续吗？ |
| Saved screenshot as %s. / Failed to save screenshot as %s. | 截图已保存到此位置： %s / 截图保存到此位置时失败： %s |
| This save was created on a different device. Maliciously constructed save files can harm your computer. Do you trust this save's creator and everyone who could have changed the file? | 这个存档是在另一个设备上创建的。恶意创建的存档文件可能会损害你的计算机。是否信任这个存档的创建者以及所有可能修改过这一文件的人？ |
| Do you trust the device the save was created on? You should only choose yes if you are the device's sole user. | 是否信任创建这个存档的设备？只有当你是这个设备的唯一使用者时，才应该选择“是”。 |

### 7.2 Ren'Py Sync 补充译法

| 原文 | 固定中文 |
|---|---|
| Sync downloaded. | 同步已下载。 |
| The Ren'Py Sync server does not have a copy of this sync. The sync ID may be invalid, or it may have timed out. | Ren'Py 同步服务器没有此同步的副本。同步 ID 可能无效，或已超时。 |
| Please enter the sync ID you generated.\nNever enter a sync ID you didn't create yourself. | 请输入你生成的同步 ID。\n切勿输入并非你自己创建的同步 ID。 |
| The sync ID is not in the correct format. | 同步 ID 格式不正确。 |
| The sync could not be decrypted. | 无法解密此同步。 |
| The sync belongs to a different game. | 此同步属于其他游戏。 |
| The sync contains a file with an invalid name. | 此同步包含文件名无效的文件。 |
| This will upload your saves to the {a=https://sync.renpy.org}Ren'Py Sync Server{/a}.\nDo you want to continue? | 这会将你的存档上传到 {a=https://sync.renpy.org}Ren'Py 同步服务器{/a}。\n确定继续吗？ |
| Enter Sync ID / Sync Success / Sync Error | 输入同步 ID / 同步成功 / 同步失败 |
| The Sync ID is: | 同步 ID 为： |
| You can use this ID to download your save on another device.\nThis sync will expire in an hour.\nRen'Py Sync is supported by {a=https://www.renpy.org/sponsors.html}Ren'Py's Sponsors{/a}. | 你可以用此 ID 在另一台设备上下载存档。\n此同步将在一小时后过期。\nRen'Py 同步由 {a=https://www.renpy.org/sponsors.html}Ren'Py 赞助者{/a} 支持。 |
| Continue / Cancel | 继续 / 取消 |

### 7.3 报错界面（引擎 `renpy/common/_errorhandling.rpym`，全游戏通用）

报错界面每次出错都会出现，下方按钮组固定，属于引擎层 UI，按下面标准译法统一；模板生成时这些串通常已在 `common.rpy` 里带 `old` 行，只需把 `new` 按表规整（纯 strings 层，不动 screen）。

| 原文 | 固定中文 |
|---|---|
| An exception has occurred. | 发生异常。 |
| Parsing the script failed. | 脚本解析失败。 |
| Rollback | 回滚 |
| Ignore | 忽略 |
| Reload | 重新加载 |
| Console | 控制台 |
| Quit | 退出 |
| Open | 打开 |
| Copy BBCode | 复制 BBCode |
| Copy Markdown | 复制 Markdown |
| Attempts a roll back to a prior time, allowing you to save or choose a different choice. | 尝试回滚到此前的时间点，以便保存进度或重新选择。 |
| Ignores the exception, allowing you to continue. | 忽略此异常并继续运行。 |
| Ignores the exception, allowing you to continue. This often leads to additional errors. | 忽略此异常并继续运行。这通常会导致更多错误。 |
| Reloads the game from disk, saving and restoring game state if possible. | 从磁盘重新加载游戏，并尽可能保存与恢复游戏状态。 |
| Opens a console to allow debugging the problem. | 打开控制台以调试此问题。 |
| Quits the game. | 退出游戏。 |
| Opens the traceback.txt file in a text editor. | 在文本编辑器中打开 traceback.txt 文件。 |
| Copies the traceback.txt file to the clipboard as BBcode for forums like https://lemmasoft.renai.us/. | 将 traceback.txt 以 BBCode 格式复制到剪贴板，便于发到 https://lemmasoft.renai.us/ 等论坛。 |
| Copies the traceback.txt file to the clipboard as Markdown for Discord. | 将 traceback.txt 以 Markdown 格式复制到剪贴板，便于发到 Discord。 |
| Opens the errors.txt file in a text editor. | 在文本编辑器中打开 errors.txt 文件。 |
| Copies the errors.txt file to the clipboard as BBcode for forums like https://lemmasoft.renai.us/. | 将 errors.txt 以 BBCode 格式复制到剪贴板，便于发到 https://lemmasoft.renai.us/ 等论坛。 |

> Ren'Py 7.3 有 `errors.txt` 两条（解析失败页），8.x 没有；按钮词 `Rollback` 全站统一「回滚」，与报错 tooltip 用词一致。traceback 日志正文保留原文。

## 8. 游戏自定义信息菜单（HUD / 档案 / 好感度 / 画廊）——必须本地化，最容易漏

游戏在**右上角 / 左上角 / 侧栏**自定义的信息菜单同样属于功能本地化，文字部分按表译成中文：

| 常见英文 | 固定中文 |
|---|---|
| Profile / Character Info / Character Profile | 人物档案 |
| Archive / Archives | 档案 |
| Affection / Affection Check | 好感度（检定） |
| Gallery / CG Gallery / Memories / Appreciation（回放场景总入口） | 画廊 |
| CG / CG Replay（画廊内图片鉴赏分类） | 图片鉴赏 |
| Scene / Scene Replay（画廊内场景回放分类） | 场景回放 |
| Status / Stats | 状态 |
| Inventory / Items | 物品 / 背包 |
| Quest / Objectives | 任务 / 目标 |
| Info / Details | 信息 / 详情 |
| Map / Locations | 地图 / 地点 |

**人物档案 / 路线统计字段**（跨游戏通用，按此统一）：

| 常见英文 | 固定中文 |
|---|---|
| Love / Affection / Relationship | 好感度 |
| Path / Route | 路线 |
| Following / Active / On Track | 正常 |
| Lost / Failed / Closed | 丢失 |
| Servitude / Devotion | 侍奉度 |
| Relation / Relationship to [x] | 关系 |
| Age / Height | 年龄 / 身高 |
| Gallery（档案内的图片收藏栏） | 画廊 |

- 这类 UI 通常写在游戏自己的 `.rpy` 的 `screen` 里（`textbutton _("…")`、`label _("…")` 或硬编码 `text "…"`），往往不在 `screens.rpy`；用 `grep -rn "profile\|archive\|affection\|gallery\|replay\|stats\|info" game/*.rpy` 逐文件找，检查它的 `translate strings` 是否漏了这些串。
- 人物信息里图片形式的文字（立绘上的数值、CG 内文字）原样保留；文字层的字段名、标签、说明、提示必须译。
- **只译原版已有的文字标题**：人物档案或画廊中已有文字标题按上表翻译；直接摆图片/图标的区域保持原样。
- **插值两类机制**：① 纯插值标题如 `text "[n]"` 因 `substitute()` 发生在 `translate_string()` 之后，需单独补 `old "[n]" / new "<角色译名>"`；② 玩家名是普通字符串（如 `[p]`/`[name]`）时，正文插值写 `[p!t]`/`[name!t]` 查翻译表，保留自定义名能力。

### 结构范式：人物档案与世界观条目

供判断「游戏自定义档案应该译到什么程度」的参照。

- **档案结构**：人物档案 + 世界观条目（通常分人物 / 地点 / 物品 / 阵营 / 事件 / 概念等分类）+ 图鉴；世界观主菜单的每个分类入口都要有中文标题。
- **人物档案字段**：`Relation:`（关系）、`Age:`（年龄）、`Height:`（身高）、`{u}Love{/u}`（好感度）、`{u}Path{/u}`（路线：`Following`→正常、`Lost`→丢失）、`{u}Servitude{/u}`（侍奉度）、`Gallery:`（画廊）。
- **长文条目**：多为数段长文，逐段全译，术语与术语表对齐。
- **译法要点**：长段落按 `(old, new)` 一对一绑定校验、保留 `[var]`/`{tag}` 转义；插值人物名按上表处理（主角名用 `!t`）；分类按钮若为图片内嵌文字，保持原样。

## 9. 统一检测流程（每次新项目做 UI 轨前跑一遍）

1. **导出**：把 `tl/<LANG>/*.rpy` 里所有 `translate <LANG> strings:` 块解析成 `(file, old, new)` 清单。
2. **功能归一**：按 §1-§8 的表格对齐（同义词归并、忽略大小写与 `Q.`/`Quick ` 写法差异），只改 `new` 行。
3. **找偏离**：new 与标准词不一致的列出来 → 只改 `strings:` 块里的 `new` 行（缩进、引号、`{#tag}` 前缀原样保留）。
   - 查转义：`grep -rn '\\\\n' tl/<LANG>/*.rpy`，命中 `\\n` 修回 `\n`；确认原文用 `/` 的并列按键保持原分隔符。
4. **编译**：`<exe> <proj> compile`；`rpy` / `rpyc` 成对；无 `errors.txt`。
5. **重打包**：补丁只含 `tl/<LANG>/{*.rpy,*.rpyc,fonts/}`，`rpa.py pack --key 0x42424242`。
6. **GUI 复核**：纯净原版副本 + 补丁启动，逐页看：主菜单 → 设置（含 Skip 的 选项之后）→ 存档/分页/时间 → 关于/帮助 → 快捷菜单 → 无障碍(Shift+A) → 提示框/云同步/报错 → **游戏内自定义信息菜单（档案/好感度/人物档案/画廊）**。核对中文是否一致、有无方框/溢出、有无留着英文的字段名。
