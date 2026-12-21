#!/usr/bin/env python3
"""Generate pixel-safe dark-mode variants for heatmap/Gabor/fMRI notebook figures.

Preserves all heatmap, Gabor filter, fMRI brain slice, and colorbar pixels untouched
while converting transparent/white backgrounds to transparent and black text/axes/ticks
to crisp light gray (#d8dee4).
"""

from __future__ import annotations

import base64
import io
import json
from collections import deque
from pathlib import Path

from PIL import Image

DARK_FG = (216, 222, 228)  # #d8dee4

# Mapping of notebook filename -> (article slug, mode)
# Modes:
#   "rgba": transparent matplotlib RGBA (gwp_demo, ridge)
#   "rgb_outer": opaque white RGB where inner white cells must be preserved (pilab_demo2, pilab_demo3)
#   "rgb_all_white": opaque white RGB where pure white is always plot background (pilab_demo1)
NOTEBOOKS: dict[str, tuple[str, str]] = {
    "gwp_demo.ipynb": ("gabor-filter-models-for-visual-neuroscience", "rgba"),
    "ridge.ipynb": ("ridge-regression-from-scratch", "rgba"),
    "pilab_demo1_rsquare.ipynb": ("pilab-tutorial-1-model-fit-and-cross-validation", "rgb_all_white"),
    "pilab_demo2_ldc.ipynb": ("pilab-tutorial-2-linear-discriminant-contrast", "rgb_outer"),
    "pilab_demo3_dataimport.ipynb": (
        "pilab-tutorial-3-importing-fmri-data-and-rois-searchlight-mapping",
        "rgb_outer",
    ),
}


def _is_standard_white_plot(im: Image.Image) -> bool:
    """Detect if an RGBA figure is actually a standard matplotlib line/scatter plot with a white axes box."""
    w, h = im.size
    px = im.load()
    white_opaque = 0
    total_opaque = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b, a = px[x, y]
            if a > 200:
                total_opaque += 1
                if r >= 250 and g >= 250 and b >= 250:
                    white_opaque += 1
    return total_opaque > 0 and (white_opaque / total_opaque) > 0.55


def _convert_white_axes_plot(im: Image.Image) -> Image.Image:
    """Convert a standard matplotlib plot (white axes box + colored lines + black text) to dark mode."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    out = im.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if r >= 245 and g >= 245 and b >= 245:
                opx[x, y] = (0, 0, 0, 0)
            elif max(r, g, b) - min(r, g, b) <= 18:
                lum = (r + g + b) // 3
                if a < 250:
                    opx[x, y] = (DARK_FG[0], DARK_FG[1], DARK_FG[2], a)
                else:
                    opx[x, y] = (DARK_FG[0], DARK_FG[1], DARK_FG[2], max(0, 255 - lum))
    return out


def convert_rgba_matplotlib(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    if _is_standard_white_plot(im):
        return _convert_white_axes_plot(im)

    w, h = im.size
    px = im.load()
    visited = [[False] * w for _ in range(h)]
    out = im.copy()
    opx = out.load()

    for y in range(h):
        for x in range(w):
            if visited[y][x] or px[x, y][3] == 0:
                continue
            comp = []
            q = deque([(x, y)])
            visited[y][x] = True
            minx = maxx = x
            miny = maxy = y
            all_dark_mono = True
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                r, g, b, _ = px[cx, cy]
                if max(r, g, b) - min(r, g, b) > 20 or max(r, g, b) > 120:
                    all_dark_mono = False
                if cx < minx:
                    minx = cx
                if cx > maxx:
                    maxx = cx
                if cy < miny:
                    miny = cy
                if cy > maxy:
                    maxy = cy
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and px[nx, ny][3] > 0:
                        visited[ny][nx] = True
                        q.append((nx, ny))

            bw, bh = maxx - minx + 1, maxy - miny + 1
            if all_dark_mono and (bw < 60 or bh < 60):
                for cx, cy in comp:
                    _, _, _, a = px[cx, cy]
                    opx[cx, cy] = (DARK_FG[0], DARK_FG[1], DARK_FG[2], a)
            else:
                comp_set = set(comp)
                for cx, cy in comp:
                    r, g, b, a = px[cx, cy]
                    if r < 25 and g < 25 and b < 25:
                        h_span = sum(1 for dx in range(-2, 3) if (cx + dx, cy) in comp_set)
                        v_span = sum(1 for dy in range(-2, 3) if (cx, cy + dy) in comp_set)
                        if h_span <= 2 or v_span <= 2:
                            opx[cx, cy] = (DARK_FG[0], DARK_FG[1], DARK_FG[2], a)
    return out


def convert_rgb_white_bg(im: Image.Image, *, remove_all_white: bool = False) -> Image.Image:
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    outer_bg = [[False] * w for _ in range(h)]

    if remove_all_white:
        for y in range(h):
            for x in range(w):
                r, g, b, _ = px[x, y]
                if r >= 245 and g >= 245 and b >= 245:
                    outer_bg[y][x] = True
    else:
        q: deque[tuple[int, int]] = deque()
        for x in range(w):
            for y in (0, h - 1):
                r, g, b, _ = px[x, y]
                if r >= 245 and g >= 245 and b >= 245 and not outer_bg[y][x]:
                    outer_bg[y][x] = True
                    q.append((x, y))
        for y in range(h):
            for x in (0, w - 1):
                r, g, b, _ = px[x, y]
                if r >= 245 and g >= 245 and b >= 245 and not outer_bg[y][x]:
                    outer_bg[y][x] = True
                    q.append((x, y))
        while q:
            cx, cy = q.popleft()
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if 0 <= nx < w and 0 <= ny < h and not outer_bg[ny][nx]:
                    r, g, b, _ = px[nx, ny]
                    if r >= 245 and g >= 245 and b >= 245:
                        outer_bg[ny][nx] = True
                        q.append((nx, ny))

    out = im.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if outer_bg[y][x]:
                opx[x, y] = (0, 0, 0, 0)

    visited = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if visited[y][x] or outer_bg[y][x]:
                continue
            comp = []
            q = deque([(x, y)])
            visited[y][x] = True
            all_mono = True
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                r, g, b, _ = px[cx, cy]
                if max(r, g, b) - min(r, g, b) > 18:
                    all_mono = False
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and not outer_bg[ny][nx]:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if all_mono:
                for cx, cy in comp:
                    r, g, b, _ = px[cx, cy]
                    lum = (r + g + b) // 3
                    opx[cx, cy] = (DARK_FG[0], DARK_FG[1], DARK_FG[2], max(0, 255 - lum))
    return out


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    blog_dir = repo_root / "content" / "blog"
    out_dir = repo_root / "content" / "images" / "nb-dark"
    out_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for nb_name, (slug, mode) in NOTEBOOKS.items():
        nb = json.loads((blog_dir / nb_name).read_text(encoding="utf-8"))
        idx = 0
        for cell in nb.get("cells", []):
            for out in cell.get("outputs", []):
                data = out.get("data", {})
                if "image/png" not in data:
                    continue
                raw = data["image/png"]
                if isinstance(raw, list):
                    raw = "".join(raw)
                im = Image.open(io.BytesIO(base64.b64decode(raw)))
                if mode == "rgba":
                    dark = convert_rgba_matplotlib(im)
                elif mode == "rgb_all_white":
                    dark = convert_rgb_white_bg(im, remove_all_white=True)
                else:
                    dark = convert_rgb_white_bg(im, remove_all_white=False)
                dest = out_dir / f"{slug}-{idx}.png"
                save_kwargs: dict[str, object] = {"optimize": True}
                if "dpi" in im.info:
                    save_kwargs["dpi"] = im.info["dpi"]
                dark.save(dest, **save_kwargs)
                count += 1
                idx += 1
        print(f"{nb_name}: generated {idx} dark figures")
    print(f"Total dark notebook figures generated: {count}")


if __name__ == "__main__":
    main()
