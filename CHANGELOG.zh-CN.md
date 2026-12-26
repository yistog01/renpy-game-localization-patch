# 更新日志

## 2026-12-26

### 新增

- **字体的空格宽度与下划线度量**（`references/typography-fidelity.md` §4）：在行高度量之外补充两项固定检查：
  - 空格宽度对齐原文：原版用空格串在 `hbox` 中定位刻度或按钮时，中文字体的空格推进宽度（`hmtx` 中 U+0020）偏大会撑宽整行并触发 `box_wrap` 折行，把并排两列挤成上下两行；用 fontTools 把派生中文字体的空格推进宽度调到被替代原字体的比例，与纵向度量一起派生。刻度数字本身可保留原版英文字体（映射前创建的原始字体 `FontGroup`）以与原文像素级对齐。
  - 下划线位置落在行框内：压缩派生字体的 `ascent / descent` 后，若 `post.underlinePosition` 比 `descent` 更低，致谢页 `{a=...}` 链接的悬停下划线会被行框裁掉；同步把 `post.underlinePosition` / `post.underlineThickness` 调到被替代原字体的比例，确保 `abs(underlinePosition) <= abs(descent)`。
- **链接下划线保真列为标准检查项**（`references/renpy-common-ui-zh.md` §4）：致谢页可引用链接（`{a=url}文本{/a}`）的 URL 与起止标签成对完整保留，只译包裹文字；不得删标签、把链接文字与后面的作者名合并，或把标点放到 `{/a}` 之前。验收时逐个悬停彩色链接，确认下划线出现、可点击且跳转地址不变。
- **Ren'Py 7 兼容**（`references/engine-mechanics.md` §4.2、`references/pitfalls.md` §9）：Ren'Py 7（如 7.3.5）没有 `config.font_name_map`，直接套用 8.x 字体映射会在 `_init_language()` 抛 `AttributeError`、游戏无法进入。改用 `config.font_replacement_map` 按 `(font, bold, italic)` 在语言回调中增删映射；`English` 按钮例外不能靠 `FontGroup` 绕开 `get_font()` 层替换，改为显式指定一份不在替换表中的原 UI 字体副本；7.x 的 `.rpyc` 必须用该游戏自带的 Ren'Py 7 编译器重新生成。
- **预填默认名与输入框实时切换语言**（`references/engine-mechanics.md` §5）：`default persistent.<name>` + `renpy.input(default=...)` 且对话直出 `[persistent.<name>]` 时，只翻提示词会让玩家直接回车写回英文默认名。做法：语言回调双向同步默认名（仅当其等于英文或中文默认名时切换，自定义名不动）；中文模式 hook `renpy.input` 替换 `default`；用 `init offset = 1` 覆盖 `screen input(prompt)`，提示按当前语言动态取值；切换语言时同步 `widget_properties["input"]["default"]`，并在输入框当前内容仍为默认名时调用 `update_text()` 刷新显示。
- **踩坑记录补两条**（`references/pitfalls.md` §8、§9）：中文字体空格宽度触发 `hbox` 折行（设置页两列掉行）；把 Ren'Py 8 字体机制套到 Ren'Py 7 游戏导致启动崩溃。踩坑记录由七条扩为九条。

### 变更

- **署名与许可**（`references/attribution.md`）：字体许可新增第二种合规呈现——原作关于页以超链接呈现开源许可证时，同样用 `{a=<官方许可网页>}此处{/a}` 指向官方许可原文，不再随补丁附带许可全文；补充英文模板、来源行与许可文本条目写法，两种方式的 `old` / `new` 都必须成对保留 `{a=...}{/a}` 且悬停下划线可见。
- `skill/SKILL.md`：工程准备补读 `script_version.txt` 确认引擎版本；视觉保真阶段把空格宽度与下划线度量列入派生检查项，补充 Ren'Py 7 走 `font_replacement_map` 的说明；参考文档摘要同步。
- `README.md` / `README.zh-CN.md`：参考文档清单说明同步（字体保真含空格与下划线度量、引擎机制含 Ren'Py 8 / 7 映射与默认名）。

## 2026-12-25

- **更正——字体范围默认规则**：中文模式下所有显示文字（含数字、拉丁字母与存档日期）全部使用对应角色的中文字体，仅 `English` 语言名按钮保留原版英文字体；英文模式下全部使用原版字体，仅 `中文` 按钮使用中文字体。此前按字符范围 `FontGroup` 分流的写法属中间弯路，现降为可选方案。

### 新增

- **视觉风格保真**：新增 `references/typography-fidelity.md`，把字体选择、行高还原与视觉验收纳入标准流程。
  - 以原文为准：先盘点原文使用的字体与角色分工（正文、UI、标题、姓名框、特殊展示字、图标符号），原文只有一款字体则中文版沿用一款，原文多款则保留对应分工与对比；取候选字体按原字号渲染样张，比较骨架、字重、字宽与标点形态后再定。
  - 语言切换与字体范围：默认在设置页加入 `English` / `中文` 切换按钮，不把中文设为启用语言；中文模式下所有显示文字（含数字、拉丁字母与存档日期）使用对应角色的中文字体，仅 `English` 按钮保留原版英文字体；英文模式下所有文字使用原版字体，仅 `中文` 按钮显式使用中文字体。整部游戏固定单一语言、游戏内无语言切换入口的「语言特供版」不加按钮，直接本地化默认语言路径。
  - 行高与排布：字号取原版值，控件坐标、边距与对齐保持原版；用 fontTools 调整 `hhea` / `OS/2` 纵向度量并按角色派生字体变体，使 `ascent + descent` 对齐被替代的原字体，同时保证 ascender / descender 容纳字形包围盒不裁切。
  - 验收要点：中英文并排核对控件位置、行高、字重与字体气质；正文与 UI 分开看；做 `English → 中文 → English → 中文` 多次往返；抽检最长 UI 文本不溢出、中文多行文本无裁切。
- **署名与许可（按需加载）**：新增 `references/attribution.md`。补丁完成后可询问「补丁制作完成，是否需要署名？」，仅当对方需要时加载：按公开发布补丁的默认逻辑添加创作者署名行、原版 Ren'Py 许可行下方的开源字体来源与许可行、以及可选的试用字体限制行，并在补丁内 `tl/<LANG>/PATCH_NOTICE.txt` 与补丁旁各附一份声明文件；署名仅使用创作者提供的名称。

### 变更

- **教程结构重排（`SKILL.md`）**：改为「零、认识引擎 → 一、工作流程 → 二、工作原则 → 三、分步详解 → 四、参考资料」。开头先建立引擎认知，工作流统一为五阶段：工程准备 → 界面文本本地化 → 具体内容翻译（留空，另行处理）→ 视觉风格保真 → 署名与交付；表述改为面向人类读者与执行智能体通用、以正向说明为主的教程写法。
- **文案文档分层**：`references/ui-style-guide.md` 升为主导文档，以「以功能为导向——看控件实际做什么，而不是看英文写了什么」为主要原则，补充措辞风格、标点与长度、标记 / 占位符 / 专名保留，以及与具体内容翻译的分工；`references/renpy-common-ui-zh.md` 降为附录，只保留 §1–§9 固定译文表与执行规则（原开头的原则与总述段落移除）。
- **引擎机制扩写**：`references/engine-mechanics.md` 保留初读概览，字体切换改写为语言级映射——`config.font_name_map` 字符串别名 + `language_callbacks[LANG]` / `[None]` 挂装还原，中文模式下整体换中文字体，`English` 按钮用原始原字体的 `FontGroup()` 绕开别名；按字符范围分流仅作为可选方案记录；补充语言特供版处理、CJK 行高与布局、插值 `!t`、默认名、完整复制 `screen`、RPA 标识符对齐等要点。
- **踩坑记录重构**：`references/pitfalls.md` 统一为「现象 / 成因 / 处理」格式，收敛为七条通用问题：按控件行为命名 UI 文案、`say` 之外的文本对象、显示层方框与间距、覆盖 `screen` 需完整复制、`!t` 按变量类型使用、字体切换双向还原、CJK 行高引起的布局变化。
- **文案默认策略细化**：按钮用动词或动宾、标签用名词；提示语去人称、句式统一；`Skip` 在 `strings:` 统一译「快进」，设置页分组标签按界面译「跳过」；同功能同译名，遇到全局字符串兼作别处按钮时取各处都成立的译法。
- `scripts/verify_alignment.py` 对齐校验失败提示改为「先修复对齐，再继续回填/打包」。
- 同步更新 `README.md`、`README.zh-CN.md`、`AGENT_INSTALL.md` 的参考文档清单与简要流程；`CREDITS.md` / `NOTICE` 清理已移除的发布脚本相关表述，`renpy-common-ui-zh.md` 中一处旧字体 sweep 措辞改为指向 `engine-mechanics.md` §4.2 的字体映射。

## 2026-12-24

- 首次公开发布：AI 可装载的 Ren'Py UI 本地化 Skill（MIT）。
- 仓库结构调整为随仓库附带 Skill 的布局：`skill/SKILL.md`（精简入口 + frontmatter）、`skill/references/`、`skill/scripts/`，根目录为 `README` / `AGENT_INSTALL` / `NOTICE` 等文档。
- 清理全部已发布文件中的环境相关路径、笔记与示例。
- 将语言机制、字体 sweep、插值、归档标识符对齐与补丁形态拆到 `references/engine-mechanics.md`，`SKILL.md` 只保留硬性规则与流程。
- 话术标准：确认框去第二人称；存档时间 `YYYY年MM月DD日 周X HH:MM`；存档分页「第{}页 / 第[text]存档页 / 上一·下一存档页」；补全报错界面按钮与 tooltip；Credits→致谢、Set to Default→恢复默认、Mute All→全部静音、Gallery→画廊（CG→图片鉴赏、Scene→场景回放）、Save Name→存档命名、Enabled/Disabled→启用/禁用。
