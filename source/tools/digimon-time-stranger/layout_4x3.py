# SPDX-FileCopyrightText: Copyright 2026 Eden DSMod fork
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit the Time Stranger guide to the 4:3 (1440x1080) companion canvas.

The generator lays every page out on the older 1240x1080 canvas.  The 4:3 pane is 200 px wider, so
this module stretches only horizontal geometry once at the end of the build.  Text keeps its
normal aspect; only its x anchor (and a wrap width) moves.  Small captions also gain one size step
so they stay readable on the 7-inch lower screen.
"""
import copy

WIDE_WIDTH = 1440
WIDE_HEIGHT = 1080


def _scale_rect(obj, sx):
    rect = obj.get("rect")
    if isinstance(rect, list) and len(rect) == 4:
        o = copy.deepcopy(obj)
        o["rect"] = [round(rect[0] * sx), rect[1], round(rect[2] * sx), rect[3]]
        return o
    return obj


def stretch_to_4x3(man):
    """Widen the default canvas instead of keeping a large second geometry in the manifest."""
    if man.get("canvas_w") == WIDE_WIDTH:
        return man
    width = man.get("canvas_w", 1240)
    sx = WIDE_WIDTH / float(width)
    for page in man.get("pages", []):
        widgets = page.get("widgets")
        if isinstance(widgets, list):
            for i, w in enumerate(widgets):
                w = _scale_rect(w, sx)
                for key in ("wrap_width", "repeat_dx", "text_inset"):
                    if isinstance(w.get(key), (int, float)):
                        w[key] = round(w[key] * sx)
                widgets[i] = w
        for s in page.get("scrolls", []):
            o = _scale_rect(s, sx)
            if o is not s:
                page["scrolls"][page["scrolls"].index(s)] = o
    man["canvas_w"] = WIDE_WIDTH
    man["canvas_h"] = WIDE_HEIGHT
    return man


def enlarge_text(man):
    """One size step on every explicit text scale; the 4:3 width makes room for it."""
    for page in man.get("pages", []):
        for w in page.get("widgets", []):
            if w.get("type") in ("label", "button", "value") and isinstance(w.get("text_scale"), int):
                w["text_scale"] += 1
    return man


def apply(man):
    stretch_to_4x3(man)
    enlarge_text(man)
    return man
