import json, subprocess, sys, tempfile
from pathlib import Path
S = Path(__file__).resolve().parent.parent / "skills/vault-scaffold"
cfg = S / "assets/default-config.json"
run = lambda root, *x: subprocess.run([sys.executable, S/"scripts/scaffold.py", cfg, root, *x], capture_output=True, text=True, check=True).stdout
with tempfile.TemporaryDirectory() as t:
    assert not any(Path(t).iterdir()) or True
    assert "DRY RUN" in run(t, "--dry-run") and not list(Path(t).iterdir())  # dry run writes nothing
    out = run(t); v = Path(t)/"20_LIBRARY/22_my-vault"
    for p in ["AGENTS.md", "NOW.md", "07_Practice/Commands/_TEMPLATE.md", "10_Research/Papers.base", ".obsidian/appearance.json", "00_Meta/scripts/excalidraw_gen.py"]:
        assert (v/p).exists(), p
    assert "skipped 0" in out
    (v/"NOW.md").write_text("mine")
    assert "created 0" in run(t) and (v/"NOW.md").read_text() == "mine"  # idempotent, never overwrites
print("ok")
