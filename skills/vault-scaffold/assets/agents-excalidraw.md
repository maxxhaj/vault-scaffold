## Diagrams: Excalidraw only, no inline SVG

Build any study/visual diagram as a native Obsidian Excalidraw file (`.excalidraw.md`) in `Excalidraw/` and embed it with `![[Name.excalidraw]]`. Never hand-write inline `<svg>`.

The `obsidian-excalidraw-plugin` reads plain scene JSON, so write the file yourself:

```
---

excalidraw-plugin: parsed
tags: [excalidraw]

---
==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠==

# Excalidraw Data

## Text Elements
%%
## Drawing
```json
{ "type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
  "elements": [...], "appState": {"gridSize":20,"viewBackgroundColor":"#14151a"}, "files": {} }
```
%%
```

Use the generator, don't hand-craft element JSON: `00_Meta/scripts/excalidraw_gen.py` (`Scene` class with `rect/ellipse/diamond/line/arrow/text/card/gradient_bar/connect`). Copy it to `/tmp`, import it, build the scene in a throwaway script.

Hard lessons:
- **Overlapping text is the #1 failure.** Use `Scene.card()` for boxed labels (auto-sizes to its text). After building, check every pair of free-standing text elements (`containerId is None`) for bbox overlap and fix all of them before writing the file.
- **Go bigger.** Body font 18-22px, titles 28-36px, 24-32px card padding, 40-50px gaps. Prefer wide horizontal layouts; check the final bounding box uses the whole canvas.
- **Dark aesthetic.** `viewBackgroundColor: "#14151a"`, bright accent strokes (`#74c0fc` `#ffa94d` `#ff8787` `#69db7c` `#e599f7` `#ffe066`, `#f1f3f5` text) over dark tinted fills.
- **Rewriting an open drawing duplicates elements** (the plugin merges by id; the generator makes fresh ids). After rewriting, tell the user to fully close and reopen that tab. "Doubled up" = this, not a geometry bug.
- **Every diagram must teach something** prose or a table doesn't say faster: a real mechanism, comparison, or mind map, not clip-art.
