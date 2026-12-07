import json, random, time, math

def rid():
    return ''.join(random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=16))

def seed():
    return random.randint(1, 2**31-1)

NOW = int(time.time()*1000)

def lerp_color(c1, c2, t):
    c1 = c1.lstrip('#'); c2 = c2.lstrip('#')
    r1,g1,b1 = int(c1[0:2],16), int(c1[2:4],16), int(c1[4:6],16)
    r2,g2,b2 = int(c2[0:2],16), int(c2[2:4],16), int(c2[4:6],16)
    r = round(r1+(r2-r1)*t); g = round(g1+(g2-g1)*t); b = round(b1+(b2-b1)*t)
    return f"#{r:02x}{g:02x}{b:02x}"

# dark-aesthetic palette: (stroke = bright accent, bg = deep tinted fill)
PALETTE = {
    "grey":   dict(stroke="#ced4da", bg="#2b2d31"),
    "blue":   dict(stroke="#74c0fc", bg="#0f2846"),
    "orange": dict(stroke="#ffa94d", bg="#452a0d"),
    "red":    dict(stroke="#ff8787", bg="#451414"),
    "green":  dict(stroke="#69db7c", bg="#0f3a1c"),
    "purple": dict(stroke="#e599f7", bg="#341a41"),
    "yellow": dict(stroke="#ffe066", bg="#453b0d"),
    "white":  dict(stroke="#f1f3f5", bg="#1b1c20"),
}
FG = "#f1f3f5"       # default bright text/line colour on dark bg
MUTED = "#909296"    # secondary/annotation text
BG = "#14151a"       # canvas background

CHAR_W = 0.62   # width of one char as a fraction of fontSize (Virgil hand-drawn font)
LINE_H = 1.4


class Scene:
    def __init__(self, bg=BG):
        self.elements = []
        self.bg = bg

    # ---------- low level ----------
    def _base(self, x, y, w, h, stroke, bg, fill, sw, sstyle, rough, roundness):
        return dict(id=rid(), type=None, x=x, y=y, width=w, height=h, angle=0,
                    strokeColor=stroke, backgroundColor=bg, fillStyle=fill,
                    strokeWidth=sw, strokeStyle=sstyle, roughness=rough, opacity=100,
                    groupIds=[], frameId=None, roundness=roundness, seed=seed(),
                    version=1, versionNonce=seed(), isDeleted=False, boundElements=None,
                    updated=NOW, link=None, locked=False)

    def rect(self, x, y, w, h, stroke=FG, bg="transparent", fill="solid",
              sw=2, sstyle="solid", rough=1, rounded=True):
        e = self._base(x, y, w, h, stroke, bg, fill, sw, sstyle, rough,
                        {"type": 3} if rounded else None)
        e["type"] = "rectangle"
        self.elements.append(e)
        return e

    def diamond(self, x, y, w, h, stroke=FG, bg="transparent", fill="solid",
                sw=2, sstyle="solid", rough=1):
        e = self._base(x, y, w, h, stroke, bg, fill, sw, sstyle, rough, None)
        e["type"] = "diamond"
        self.elements.append(e)
        return e

    def ellipse(self, x, y, w, h, stroke=FG, bg="transparent", fill="solid",
                sw=2, sstyle="solid", rough=1):
        e = self._base(x, y, w, h, stroke, bg, fill, sw, sstyle, rough, None)
        e["type"] = "ellipse"
        self.elements.append(e)
        return e

    def bind_text(self, container, text, fontSize, color):
        lines = text.split("\n")
        w = max(len(l) for l in lines) * fontSize * CHAR_W
        h = len(lines) * fontSize * LINE_H
        tx = container["x"] + container["width"]/2 - w/2
        ty = container["y"] + container["height"]/2 - h/2
        t = dict(id=rid(), type="text", x=tx, y=ty, width=w, height=h, angle=0,
                 strokeColor=color, backgroundColor="transparent", fillStyle="solid",
                 strokeWidth=2, strokeStyle="solid", roughness=1, opacity=100,
                 groupIds=[], frameId=None, roundness=None, seed=seed(), version=1,
                 versionNonce=seed(), isDeleted=False, boundElements=None, updated=NOW,
                 link=None, locked=False, text=text, fontSize=fontSize, fontFamily=1,
                 textAlign="center", verticalAlign="middle", containerId=container["id"],
                 originalText=text, lineHeight=LINE_H, baseline=int(fontSize*0.85))
        container["boundElements"] = [{"id": t["id"], "type": "text"}]
        self.elements.append(t)
        return t

    def text(self, x, y, text, fontSize=20, color=FG, align="left", fontFamily=1, angle=0):
        lines = text.split("\n")
        w = max(len(l) for l in lines) * fontSize * CHAR_W
        h = len(lines) * fontSize * LINE_H
        t = dict(id=rid(), type="text", x=x, y=y, width=w, height=h, angle=angle,
                 strokeColor=color, backgroundColor="transparent", fillStyle="solid",
                 strokeWidth=2, strokeStyle="solid", roughness=1, opacity=100,
                 groupIds=[], frameId=None, roundness=None, seed=seed(), version=1,
                 versionNonce=seed(), isDeleted=False, boundElements=None, updated=NOW,
                 link=None, locked=False, text=text, fontSize=fontSize, fontFamily=fontFamily,
                 textAlign=align, verticalAlign="top", containerId=None,
                 originalText=text, lineHeight=LINE_H, baseline=int(fontSize*0.85))
        self.elements.append(t)
        return t

    def arrow(self, x1, y1, x2, y2, stroke=FG, sw=2, sstyle="solid", rough=1,
              endArrow="arrow", startArrow=None, dashed=False, bend=None):
        x = min(x1, x2); y = min(y1, y2)
        w = abs(x2 - x1); h = abs(y2 - y1)
        points = [[x1 - x, y1 - y]]
        if bend:
            mx = (x1+x2)/2 - x + bend[0]; my = (y1+y2)/2 - y + bend[1]
            points.append([mx, my])
        points.append([x2 - x, y2 - y])
        e = dict(id=rid(), type="arrow", x=x, y=y, width=w, height=h, angle=0,
                 strokeColor=stroke, backgroundColor="transparent", fillStyle="solid",
                 strokeWidth=sw, strokeStyle="dashed" if dashed else sstyle, roughness=rough,
                 opacity=100, groupIds=[], frameId=None, roundness={"type": 2}, seed=seed(),
                 version=1, versionNonce=seed(), isDeleted=False, boundElements=None,
                 updated=NOW, link=None, locked=False, points=points,
                 lastCommittedPoint=None, startBinding=None, endBinding=None,
                 startArrowhead=startArrow, endArrowhead=endArrow)
        self.elements.append(e)
        return e

    def line(self, points_abs, stroke=FG, sw=2, sstyle="solid", rough=1, dashed=False,
             bg="transparent", fill="solid", closed=False):
        xs = [p[0] for p in points_abs]; ys = [p[1] for p in points_abs]
        x, y = min(xs), min(ys)
        pts = [[p[0]-x, p[1]-y] for p in points_abs]
        e = dict(id=rid(), type="line", x=x, y=y, width=max(xs)-x, height=max(ys)-y, angle=0,
                 strokeColor=stroke, backgroundColor=bg, fillStyle=fill,
                 strokeWidth=sw, strokeStyle="dashed" if dashed else sstyle, roughness=rough,
                 opacity=100, groupIds=[], frameId=None, roundness={"type": 2}, seed=seed(),
                 version=1, versionNonce=seed(), isDeleted=False, boundElements=None,
                 updated=NOW, link=None, locked=False, points=pts,
                 lastCommittedPoint=None, startBinding=None, endBinding=None,
                 startArrowhead=None, endArrowhead=None)
        if closed:
            e["polygon"] = True
        self.elements.append(e)
        return e

    # ---------- high level ----------
    def card(self, x, y, lines, palette="grey", w=None, h=None, fontSize=18, pad=28, rounded=True, rough=1):
        if isinstance(lines, str):
            lines = lines.split("\n")
        # flatten: a caller may pass a list item that itself contains "\n" —
        # measure real rendered lines, not the pre-join count (bug: this used
        # to count "a\nb" as one 80-char line instead of two 40-char lines).
        lines = [sub for item in lines for sub in item.split("\n")]
        text_txt = "\n".join(lines)
        colors = PALETTE[palette] if isinstance(palette, str) else palette
        max_len = max(len(l) for l in lines)
        need_w = max_len * fontSize * CHAR_W * 1.12 + pad*2
        need_h = len(lines) * fontSize * LINE_H + pad*2
        width = max(w or 0, need_w)
        height = max(h or 0, need_h)
        r = self.rect(x, y, width, height, stroke=colors["stroke"], bg=colors["bg"], fill="solid", rounded=rounded, rough=rough, sw=2)
        self.bind_text(r, text_txt, fontSize, colors["stroke"])
        return r

    def anchor(self, card, side):
        x, y, w, h = card["x"], card["y"], card["width"], card["height"]
        return {
            "top": (x + w/2, y), "bottom": (x + w/2, y + h),
            "left": (x, y + h/2), "right": (x + w, y + h/2),
            "center": (x + w/2, y + h/2),
        }[side]

    def connect(self, a, sideA, b, sideB, color=FG, sw=2, dashed=False, bend=None, endArrow="arrow"):
        x1, y1 = self.anchor(a, sideA)
        x2, y2 = self.anchor(b, sideB)
        return self.arrow(x1, y1, x2, y2, stroke=color, sw=sw, dashed=dashed, bend=bend, endArrow=endArrow)

    def gradient_bar(self, x, y, w, h, c1, c2, n=48, stroke_labels=FG):
        seg_w = w / n
        for i in range(n):
            col = lerp_color(c1, c2, i/(n-1))
            self.rect(x + i*seg_w, y, seg_w+0.6, h, stroke=col, bg=col, fill="solid", rough=0, sw=0.5, rounded=False)

    def to_scene_json(self):
        return json.dumps({
            "type": "excalidraw", "version": 2, "source": "https://excalidraw.com",
            "elements": self.elements,
            "appState": {"gridSize": 20, "viewBackgroundColor": self.bg},
            "files": {}
        }, indent=1)


def write_excalidraw_file(path, scene: Scene):
    body = f"""---

excalidraw-plugin: parsed
tags: [excalidraw]

---
==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠== You can decompress Drawing data with the command palette: 'Decompress current Excalidraw file'. For more info check in plugin settings under 'Saving'


# Excalidraw Data

## Text Elements
%%
## Drawing
```json
{scene.to_scene_json()}
```
%%"""
    with open(path, "w") as f:
        f.write(body)
