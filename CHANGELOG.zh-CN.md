# 更新日志

## 2026-12-24

- 首次公开发布：AI 可装载的 Ren'Py UI 本地化 Skill（MIT）。
- 仓库结构调整为随仓库附带 Skill 的布局：`skill/SKILL.md`（精简入口 + frontmatter）、`skill/references/`、`skill/scripts/`，根目录为 `README` / `AGENT_INSTALL` / `NOTICE` 等文档。
- 清理全部已发布文件中的环境相关路径、笔记与示例。
- 将语言机制、字体 sweep、插值、归档标识符对齐与补丁形态拆到 `references/engine-mechanics.md`，`SKILL.md` 只保留硬性规则与流程。
- 话术标准：确认框去第二人称；存档时间 `YYYY年MM月DD日 周X HH:MM`；存档分页「第{}页 / 第[text]存档页 / 上一·下一存档页」；补全报错界面按钮与 tooltip；Credits→致谢、Set to Default→恢复默认、Mute All→全部静音、Gallery→画廊（CG→图片鉴赏、Scene→场景回放）、Save Name→存档命名、Enabled/Disabled→启用/禁用。
