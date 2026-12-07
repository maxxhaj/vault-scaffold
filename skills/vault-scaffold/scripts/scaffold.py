#!/usr/bin/env python3
"""Create the vault/workspace folder structure from a JSON config. Stdlib only.

usage: scaffold.py CONFIG.json ROOT [--dry-run]
Never overwrites: existing files are skipped and reported.
"""
import json, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
made, skipped = [], []

def mk(p: Path, dry):
    if not p.exists():
        made.append(f"{p}/")
        if not dry: p.mkdir(parents=True)

def put(p: Path, text: str, dry):
    if p.exists(): skipped.append(str(p)); return
    made.append(str(p))
    if not dry:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf8")

def base(folder, name):
    return f'filters:\n  and:\n    - file.inFolder("{folder}")\nviews:\n  - type: table\n    name: {name}\n'

# kind -> (extra dirs, {file: content-fn(folder, name, blurb)})
def front_door(tags, extra=""):
    return lambda f, n, b: (f"---\nStatus: Active\nPinned: true\ntags: [{tags}]\n---\n"
        f"## {n} — front door\n\n{b}\n\n### Live state\n| | |\n|---|---|\n| **Now** | _fill in_ |\n| **Next** | _fill in_ |\n{extra}")

DRILL_CMD = ("---\ncommand: CMD-XXX\ndate: {{date}}\ntime_min:\ntier:\nverdict:\nredo_due:\n---\n"
             "## Rules\n\n## Approach\n\n## Bugs Hit\n\n## Verdict\n\n## Tier Reasoning\n\n## Redo Attempt (only if hint-assisted)\n")
KINDS = {
    "drill":    (["Commands"], {"_Index.md": front_door("drill"), "Commands/_TEMPLATE.md": lambda *a: DRILL_CMD,
                                "Progress.base": lambda f, n, b: base(f + "/Commands", "Commands")}),
    "research": (["Papers"],   {"_Index.md": front_door("research"), "Papers.base": lambda f, n, b:
                                base(f + "/Papers", "Papers").replace("and:\n", "and:\n    - 'note.type == \"paper\"'\n", 1)}),
    "tracker":  ([],           {"_Index.md": front_door("tracker"), "Daily-Log.md": lambda f, n, b: f"# {n} — daily log\n\n| Date | Entry |\n|---|---|\n"}),
    "project":  ([],           {"_Index.md": front_door("project"), "Log.md": lambda f, n, b: f"# {n} — log\n",
                                "Devlog.base": lambda f, n, b: base(f, "Devlog")}),
    "journal":  (["Check-ins"], {"_Index.md": front_door("journal"), "Journal.md": lambda f, n, b: f"# {n} — journal\n\n> Private. Never share.\n"}),
    "plain":    ([],           {"_Index.md": front_door("misc")}),
}

def agents_md(c):
    doms = "\n".join(f"- `{d['folder']}/` — {d['blurb']}" for d in c["domains"])
    s = (f"# AGENTS.md — conventions for {c['owner']}'s vault\n\n"
         "## Layout\n- `00_Meta/` conventions, scripts, policies\n- `01_Notes/` study notes, one folder per subject\n"
         "- `02_Projects/` project docs · `03_Lifestyle/` · `04_Assets/` · `05_Templates/` · `06_Utilities/`\n"
         f"{doms}\n- `reports/` agent-written reports (proposals, not facts)\n\n"
         "## Rules\n- Every domain folder has an `_Index.md` front door. Read it first; keep it current.\n"
         "- Frontmatter: `Status:` (Active/Done/Superseded), `Pinned:`, `tags:`.\n"
         "- `NOW.md` is the live board; `PROJECT_MEMORY_INDEX.md` is the new-session entry point.\n"
         "- Move/rename notes through Obsidian so links update.\n")
    if c["modules"].get("privacy"): s += "- Sharing: obey `00_Meta/Privacy and sharing boundary.md`. Default is deny.\n"
    if c["modules"].get("excalidraw"): s += "\n" + (ASSETS / "agents-excalidraw.md").read_text(encoding="utf8")
    return s

NOW = lambda c: ("---\nStatus: Active\nPinned: true\n---\n## Right Now — command center\n\n| Process | State | Next action |\n|---|---|---|\n| _example_ | 🟢 | _fill in_ |\n\n"
    "**Systems:** " + " · ".join(f"[[{d['folder']}/_Index|{d['name']}]]" for d in c["domains"]) + "\n\nHistory goes to an archive note, not here.\n")

MEMORY = lambda c: (f"# {c['owner']} — project memory index\n\nLast reconciled: _date_. **New-session entry point**, not a live dashboard.\n\n"
    "## Vocabulary\n- **verified** observed in vault/device/logs · **reported** recorded in a source that may be stale · **proposed** not built · **open** not established.\n"
    "Recheck source files before asserting \"current\".\n\n## User intent and preferences\n- _fill in: devices, how you like notes presented, constraints_\n\n"
    "## Source map\n| Need | Start here |\n|---|---|\n| Conventions | [[AGENTS]] |\n| Live board | [[NOW]] |\n")

PRIVACY = ("# Privacy and sharing boundary\n\nDefault is **deny**. Nothing is shared because it exists in the vault.\n\n"
    "- `private-never-share`: health, identity, credentials, finance, journals, anything marked so.\n- `review-before-share`: everything else.\n"
    "- `share-candidate`: a reviewed *copy* in a separate capsule, never inferred from a folder.\n\n"
    "Never include: `.obsidian/`, `.trash/`, sync folders, `.env`, plugin data, `*conflict*` files, unchecked transclusions, executable HTML/scripts.\n\n"
    "Release ritual: name recipient+purpose+files → generate a manifest incl. embeds → share a separate reviewed export, read-only → note the revoke step.\n")

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    dry = "--dry-run" in sys.argv
    if len(a) != 2: sys.exit(__doc__)
    c = json.load(open(a[0], encoding="utf8")); root = Path(a[1]).expanduser()
    names = [c["vault"]] + [d["name"] for d in c["domains"]] + c["subjects"] + [z for z in c["zones"]] + [k for v in c["zones"].values() for k in v]
    bad = [n for n in names if ".." in n.split("/") or n.startswith("/") or "\\" in n]
    if bad or "/" in c["vault"] or any("/" in d["name"] for d in c["domains"]): sys.exit(f"unsafe names: {bad}")
    c.setdefault("modules", {}); c.setdefault("accent", "#d7a55d")
    for z, kids in c["zones"].items():
        mk(root / z, dry)
        for k in kids: mk(root / z / k, dry)
    v = root / "20_LIBRARY" / f"22_{c['vault']}"
    for d in ["00_Meta/scripts", "02_Projects/Projects Docs/Personal Projects", "02_Projects/Projects Docs/Hackathons", "03_Lifestyle",
              "04_Assets/Assets", "04_Assets/Timetables", "05_Templates/Templates", "06_Utilities", "reports"] + [f"01_Notes/{s}" for s in c["subjects"]]:
        mk(v / d, dry)
    put(v / "05_Templates/Templates/Note-Template.md", "---\nStatus: In Progress\ndate: {{date}}\ntags: []\n---\n# {{title}}\n", dry)
    for i, d in enumerate(c["domains"], start=7):
        d["folder"] = f"{i:02d}_{d['name']}"
        extra, files = KINDS[d["kind"]]
        mk(v / d["folder"], dry)
        for e in extra: mk(v / d["folder"] / e, dry)
        for f, fn in files.items(): put(v / d["folder"] / f, fn(d["folder"], d["name"], d["blurb"]), dry)
    put(v / "AGENTS.md", agents_md(c), dry)
    put(v / "NOW.md", NOW(c), dry)
    put(v / "PROJECT_MEMORY_INDEX.md", MEMORY(c), dry)
    m = c["modules"]
    if m.get("privacy"): put(v / "00_Meta/Privacy and sharing boundary.md", PRIVACY, dry)
    if m.get("excalidraw"):
        mk(v / "Excalidraw", dry)
        put(v / "00_Meta/scripts/excalidraw_gen.py", (ASSETS / "excalidraw_gen.py").read_text(encoding="utf8"), dry)
    if m.get("obsidian_config"):
        o = v / ".obsidian"
        core = {k: True for k in "file-explorer global-search switcher graph backlink canvas outgoing-link tag-pane properties page-preview daily-notes templates note-composer command-palette editor-status bookmarks outline word-count slides workspaces file-recovery bases".split()}
        put(o / "core-plugins.json", json.dumps(core, indent=2), dry)
        put(o / "templates.json", json.dumps({"folder": "05_Templates/Templates"}), dry)
        put(o / "hotkeys.json", json.dumps({"app:toggle-left-sidebar": [{"modifiers": ["Mod", "Shift"], "key": "B"}],
            "app:toggle-right-sidebar": [{"modifiers": ["Mod", "Shift"], "key": "S"}]}, indent=2), dry)
        ap = {"accentColor": c["accent"], "showRibbon": True}
        if m.get("theme"):
            ap["enabledCssSnippets"] = ["scaffold-dark"]
            css = (ASSETS / "scaffold-dark.css").read_text(encoding="utf8").replace("#d7a55d", c["accent"])
            put(o / "snippets/scaffold-dark.css", css, dry)
        put(o / "appearance.json", json.dumps(ap, indent=2), dry)
    print(("DRY RUN — " if dry else "") + f"created {len(made)}, skipped {len(skipped)} existing")
    for p in made: print("  +", p)
    for p in skipped: print("  =", p)

if __name__ == "__main__": main()
