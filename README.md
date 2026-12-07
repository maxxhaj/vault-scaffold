# vault-scaffold

A Claude Code skill that reproduces an Obsidian second-brain vault + numbered workspace layout and customises it to you through a short interview. Structure only: no notes, no personal data.

## Install

As a plugin (recommended):
```
/plugin marketplace add mdminhaj-2106/vault-scaffold
/plugin install vault-scaffold@vault-scaffold
```
Or manually: copy `skills/vault-scaffold/` into `~/.claude/skills/`.

## Use

In Claude Code say: **"scaffold my vault"** (or run `/vault-scaffold`). Claude asks your name, root folder, domains, subjects and modules, shows a dry run, then builds it.

Without Claude: `python3 skills/vault-scaffold/scripts/scaffold.py my-config.json ~/Knowledge\ Base [--dry-run]` (start from `skills/vault-scaffold/assets/default-config.json`; Python 3 stdlib only).

## Test
`python3 tests/test_scaffold.py`
