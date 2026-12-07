---
name: vault-scaffold
description: Scaffold an Obsidian second-brain vault plus a numbered workspace folder tree (code / builds / library / learning / brand / projects), with AI-agent conventions (AGENTS.md, NOW.md, PROJECT_MEMORY_INDEX.md), domain "front door" folders, Bases dashboards, optional dark theme and Excalidraw diagram tooling. Structure only, no personal content. Use when the user wants to set up, replicate, or extend this vault layout, says "scaffold my vault", "set up a second brain", "install the vault structure", or asks to add a new domain folder to a vault made by this skill.
---

# vault-scaffold

Reproduces a proven vault + workspace layout, **structure only**, then tailors it to whoever is installing it. Nothing is overwritten: existing files are skipped and reported.

## What it builds

```
<ROOT>/                      workspace root (default ~/Knowledge Base)
  00_CODE/ 10_BUILDS/ 30_LEARNING/ 40_BRAND/ 50_PROJECTS/   work zones (code, live builds, learning, brand/assets, projects)
  20_LIBRARY/
    22_<vault>/              the Obsidian vault
      00_Meta 01_Notes 02_Projects 03_Lifestyle 04_Assets 05_Templates 06_Utilities
      07..NN_<Domain>/       one numbered folder per life/work domain, each with an _Index.md "front door"
      Excalidraw/ reports/
      AGENTS.md  NOW.md  PROJECT_MEMORY_INDEX.md
      .obsidian/             core plugins, templates folder, hotkeys, accent colour, optional dark theme
```

Domain kinds: `drill` (Commands/ + template + dashboard), `research` (Papers/ + Papers.base), `tracker` (daily log), `project` (log + devlog base), `journal` (check-ins), `plain`.

## Procedure

1. **Locate assets.** `SKILL_DIR` is this skill's directory. Copy `assets/default-config.json` to a temp file; that copy is the only thing you edit.
2. **Interview the user** (use AskUserQuestion, batch questions, 1-4 at a time). Never assume:
   - Their name (`owner`), vault folder name (`vault`, kebab-case), and workspace root path (ask; default `~/Knowledge Base`; if the folder already has content, say so).
   - **Workspace zones**: keep, rename, or drop each of the six; edit sub-folders to their reality (e.g. their school and terms under `20_LIBRARY`, clients under `23_freelance`).
   - **Subjects** for `01_Notes` (their courses/fields).
   - **Domains**: show the default list with its kinds; ask which to keep, rename, add (pick a kind) or remove. Order in the list = folder numbers from 07.
   - **Modules**: `obsidian_config` (core plugins/hotkeys/templates), `theme` (dark CSS), `excalidraw` (diagram rules + generator), `privacy` (sharing-boundary policy). Default all on.
   - Accent colour hex (default `#d7a55d`).
3. **Dry run**, show the tree, get a go-ahead:
   `python3 SKILL_DIR/scripts/scaffold.py /tmp/cfg.json ROOT --dry-run`
4. **Apply** (same command, no flag). Report created vs skipped.
5. **Personalise the generated notes** from what you learned: fill `PROJECT_MEMORY_INDEX.md` "User intent and preferences", seed `NOW.md` with their real live items, and tweak each domain's `_Index.md` blurb. Keep it short; they will grow it.
6. **Tell the user the manual steps** (the script does not install plugins):
   - Open `<ROOT>/20_LIBRARY/22_<vault>` as a vault in Obsidian (Open folder as vault).
   - Settings → Appearance → CSS snippets → enable `scaffold-dark` (if the theme module is on).
   - Recommended community plugins, install from Settings → Community plugins: Dataview, Calendar, Excalidraw, Homepage, Banners, Style Settings, Hover Editor, Icon Folder, Local REST API.
   - If they sync the vault, exclude `.obsidian/workspace*.json` to avoid conflict copies.

## Adding a domain later

Edit the config's `domains` list (append, don't reorder: numbers come from position), re-run. Existing folders are skipped; only the new one is created.

## Rules

- Never write outside ROOT. Never overwrite. Never copy anyone's notes: this skill contains structure only.
- Config values are used as folder names: refuse path separators or `..` in names.
- If the user already has a vault there, run `--dry-run` first and show what would be skipped before applying.
