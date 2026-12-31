# Install & Update Guide for AI Agents

This repository ships one agent skill: `renpy-game-localization-patch`, located in the `skill/` directory. The skill entry point is `skill/SKILL.md`; its `references/` and `scripts/` must stay next to `SKILL.md`.

## Install

1. Get the repository contents, either by cloning it:
   ```bash
   git clone https://github.com/yistog01/renpy-game-localization-patch.git
   ```
   or by downloading `renpy-game-localization-patch-YYYY-MM-DD.zip` from the Releases page and extracting it (the archive already contains a top-level `renpy-game-localization-patch/` folder).
2. Place the skill folder in the skills directory your agent reads, named exactly `renpy-game-localization-patch`:
   - From a clone: copy `<repo>/skill/` to `<skills-dir>/renpy-game-localization-patch/`.
   - From the release zip: move the extracted `renpy-game-localization-patch/` folder into `<skills-dir>/`.
   - Example skills directories: `~/.workbuddy/skills/`, `~/.claude/skills/`.
3. Stop when `<skills-dir>/renpy-game-localization-patch/SKILL.md` exists with `references/` and `scripts/` beside it.

## Verify

- `SKILL.md` starts with YAML frontmatter containing `name: renpy-game-localization-patch` and `description`.
- `references/` contains `renpy-common-ui-zh.md`, `ui-style-guide.md`, `typography-fidelity.md`, `image-localization.md`, `attribution.md`, `engine-mechanics.md`, `pitfalls.md`.
- `scripts/` contains `rpa.py`, `strip_scripts_from_rpa.py`, `scan_untranslatable.py`, `extract_entries.py`, `apply_translations.py`, `lint_translation.py`, `verify_alignment.py`, `snap.py`.
- `python scripts/lint_translation.py --help` exits 0 (Python 3 standard library only).

## Update

- Clone: `git pull`, then replace the installed skill folder with the updated `skill/` directory.
- Prefer release archives: download the newest `YYYY-MM-DD` zip, remove the old installed folder, extract the new one.
- Re-run the verification steps after updating. Do not merge old and new folders by hand.

## Use

Read `SKILL.md` first and follow its workflow. All wording rules live in `references/renpy-common-ui-zh.md`; engine details in `references/engine-mechanics.md`. The skill only localizes UI and engine strings (including source-driven font choice, visual fidelity and image-embedded interface text) and builds a `tl/<LANG>/` patch archive; it does not translate dialogue or narrative text. Load `references/attribution.md` only when attribution is requested.
