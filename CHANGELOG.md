# Changelog

## 2026-12-24

- Initial public release: an AI-loadable Ren'Py UI localization skill (MIT).
- Repository restructured to match the bundled-skill layout: `skill/SKILL.md` (compact entry point with frontmatter), `skill/references/`, `skill/scripts/`, plus `README` / `AGENT_INSTALL` / `NOTICE` docs at the root.
- Removed environment-specific paths, notes, and examples from all published files.
- `references/engine-mechanics.md` split out of `SKILL.md` (language switching, font sweep, interpolation, archive identifier alignment, patch layout).
- Fixed wording standard: confirmation dialogs without second person, save time `YYYY年MM月DD日 周X HH:MM`, save paging `第{}页` / `第[text]存档页` / `上一·下一存档页`, full error-screen labels and tooltips, Credits → 致谢, Set to Default → 恢复默认, Mute All → 全部静音, Gallery → 画廊 (CG → 图片鉴赏, Scene → 场景回放), Save Name → 存档命名, Enabled/Disabled → 启用/禁用.
