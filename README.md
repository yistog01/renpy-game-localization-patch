# Ren'Py Game Localization Patch Skill

[English](README.md) · [中文](README.zh-CN.md) · [Credits & Provenance](CREDITS.md) · [Changelog](CHANGELOG.md)

A Chinese-language tutorial and executable workflow for **UI / interface localization** of Ren'Py games into Chinese, written for both human readers and executing AI agents. It covers engine strings, in-game menus, custom information screens, and image-embedded interface text (menu buttons, title cards, save placeholders, etc.), and delivers a single `tl/<LANG>/` patch archive that drops straight into the game's `game/` folder. Dialogue and narrative translation is out of scope.

**Core idea**: engine-wide and cross-game UI strings are *functional localization*, not translation. AI maps them directly from a fixed Chinese wording table into `translate <LANG> strings:` — never through a translation model. All changes are language-scoped: switching back to the original language restores the untouched game.

## Install

### Option 1: Clone and copy the skill folder (recommended)

```bash
git clone https://github.com/yistog01/renpy-game-localization-patch.git
cp -r renpy-game-localization-patch/skill ~/.workbuddy/skills/renpy-game-localization-patch
```

The skill entry point is `skill/SKILL.md`; `references/` and `scripts/` sit next to it. No build step.

### Option 2: Download a dated release

Open [Releases](https://github.com/yistog01/renpy-game-localization-patch/releases), download the latest `renpy-game-localization-patch-YYYY-MM-DD.zip`, and extract it into your agent's skills directory so that `renpy-game-localization-patch/SKILL.md` lands at the top level.

Agents installing or updating the skill can follow [AGENT_INSTALL.md](AGENT_INSTALL.md).

## Repository layout

```
README.md / README.zh-CN.md   Project overview (EN / ZH)
AGENT_INSTALL.md              Step-by-step install & update guide for AI agents
CHANGELOG.md / .zh-CN.md      Dated change log
LICENSE                       MIT
NOTICE                        Third-party attributions and license boundaries
CREDITS.md                    Method provenance
skill/
  SKILL.md                    Skill entry point (零、认识引擎 → 一、工作流程 → 二、工作原则 → 三、分步详解 → 四、参考资料)
  references/
    renpy-common-ui-zh.md     Appendix: fixed Chinese wording tables & rules (§1-§9)
    ui-style-guide.md         Leading guide: function-oriented translation principles & style
    typography-fidelity.md    Text presentation fidelity: source-driven font choice, weight matching, line-height / space / underline metrics and review
    image-localization.md     Image presentation fidelity: inventory, erase, re-typeset, specs and review for text baked into images
    attribution.md            Loaded on demand: attribution question, default public credit logic & templates (incl. link-style licence)
    engine-mechanics.md       Language switch, font mapping (Ren'Py 8 / 7) & CJK metrics, interpolation & default names, archive IDs
    pitfalls.md               Other issues (symptom / cause / handling)
  scripts/
    rpa.py                    RPA-3.0 list / unpack / pack
    strip_scripts_from_rpa.py Build an asset-only archive so translation IDs stay aligned
    scan_untranslatable.py    Find strings the engine does not extract
    extract_entries.py        Extract exact translatable entries
    apply_translations.py     Write translations back by exact line
    lint_translation.py       Translation file syntax check
    verify_alignment.py       Source anchoring / markup check
    snap.py                   Full-screen capture for GUI verification
```

## What the skill does

| Section of `references/renpy-common-ui-zh.md` | Scope |
|---|---|
| §1 | Main menu / navigation |
| §2 | Preferences / settings |
| §3 | Save/load pages (time format, paging, slots, common terms) |
| §4 | About / Help / Credits |
| §5 | Quick menu (including the Fast Forward vs Skip distinction) |
| §6 | Accessibility menu |
| §7 | Confirmation dialogs, Ren'Py Sync, error screen |
| §8 | Game-specific info screens (profiles / affection / routes / gallery) |
| §9 | Unified verification flow and GUI review order |

### Quick workflow

1. **Project preparation**: read `engine-mechanics.md`, copy the original game to a working directory, unpack/decompile and locate the language-switch mechanism; do all further work on the copy.
2. **Interface text localization**: `<exe> <proj> translate chinese` generates the template; read `ui-style-guide.md` (leading guide) for function-oriented principles and overall style, then consult the appendix `renpy-common-ui-zh.md` for fixed wording and update `strings:` `new` lines; add character display names, input defaults and a language toggle (single-language builds localize the default path directly); use `scan_untranslatable.py` to include strings outside `_()` that the package may not cover.
3. **Narrative content translation**: left blank / handled separately (outside this Skill).
4. **Visual style fidelity**: for engine-rendered text, choose CJK typefaces fitting the original style, derive metric-matched variants and switch fonts at the language level (in Chinese mode all text uses the Chinese font except the `English` button, which keeps the original English font; in English mode all text uses the original fonts except the `中文` button); for text baked into images, replace only the original glyph pixels and re-typeset following the original ink height, layout and state; `compile` and confirm `.rpy`/`.rpyc` pairs and no `errors.txt`; install on a clean original copy and verify every screen visually.
5. **Attribution and delivery**: `python scripts/rpa.py pack <stage> <out.rpa> --key 0x42424242`; after acceptance, ask about attribution on demand and load `references/attribution.md` if wanted; deliver path, manifest, SHA256, install steps and acceptance checklist.

See `skill/SKILL.md` for the full workflow.

## License & credits

Original content in this repository is licensed under the [MIT License](LICENSE). The methodology originated from the Ren'Py translation tutorial by **Moskys**, in the Chinese translation by **尼特 (Ni Te)** (*Renpy游戏翻译教程 V2.0*). The tutorial carries no explicit open-source license, so its text is not redistributed here. Attribution, derived concepts, and license boundaries for Ren'Py (MIT) and UnRen are recorded in [NOTICE](NOTICE) and [CREDITS.md](CREDITS.md).
