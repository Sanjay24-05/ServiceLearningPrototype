"""One sentence builder for languages described by a phrase table (Kannada, Tamil, Malayalam).

The logic mirrors the English builders (thresholds, which variant applies); every word comes from
the table, so a native speaker can correct the wording without touching code. Sentences name an
object first and then talk about it with a pronoun, so names from the deck stay in quotation marks
and never take a case ending.
"""
from __future__ import annotations

import re

from slideproof.units import Rect

_GENERIC_IMAGE_NAME = re.compile(
    r"^(image\d*\.\w+|picture\s*\d*(\.\w+)?|img[_ ]?\d+\.\w+)$", re.IGNORECASE)
_ROWS = ("top", "middle", "bottom")
_COLS = ("left", "centre", "right")


def make(P: dict) -> dict:
    """Build every name in the language API from the phrase table P."""

    def first_words(text: str, n: int = 6) -> str:
        words = text.split()
        out = " ".join(words[:n])
        return out + "…" if len(words) > n else out

    def has_text(el) -> bool:
        return bool(el.text and el.text.strip())

    def quoted(kind_key: str, name: str) -> str:
        return P["quoted"].format(kind=P["kind"][kind_key], name=name)

    def numbered(kind_key: str, n: int) -> str:
        return P["numbered"].format(kind=P["kind"][kind_key], n=n)

    def element_label(el, slide) -> str:
        kind = el.kind
        if kind == "title":
            return P["the_title"] if has_text(el) else P["empty"]["title"]
        if kind in ("body", "textbox"):
            if not has_text(el):
                return P["empty"].get(el.placeholder_type or "", P["empty"]["text"])
            return quoted("textbox", first_words(el.text or ""))
        if kind == "picture":
            alt = (el.image.alt or "").strip() if el.image else ""
            fname = (el.image.filename or "").strip() if el.image else ""
            if _GENERIC_IMAGE_NAME.match(alt):
                alt = ""
            if _GENERIC_IMAGE_NAME.match(fname):
                fname = ""
            name = alt or fname
            if name:
                return quoted("picture", name)
            pics = [e for e in slide.elements if e.kind == "picture"]
            return numbered("picture", pics.index(el) + 1)
        if kind == "shape":
            if has_text(el):
                return quoted("shape", first_words(el.text))
            shapes = [e for e in slide.elements if e.kind == "shape" and not has_text(e)]
            return numbered("shape", shapes.index(el) + 1)
        if kind in ("table", "chart"):
            return P["kind"][kind]
        return P["kind"]["object"]

    def third(v, lo, size) -> int:
        return min(2, max(0, int((v - lo) / size * 3)))

    def grid_location(rect: Rect, slide: Rect) -> str:
        wide, tall = rect.w >= 0.9 * slide.w, rect.h >= 0.9 * slide.h
        cx, cy = rect.center
        row, col = third(cy, slide.y, slide.h), third(cx, slide.x, slide.w)
        if wide and tall:
            return P["loc"]["whole"]
        if wide:
            return P["loc"]["across"][_ROWS[row]]
        if tall:
            return P["loc"]["down"][_COLS[col]]
        return P["loc"]["at"][f"{_ROWS[row]} {_COLS[col]}"]

    def coverage_phrase(f: float) -> str:
        c = P["coverage"]
        return (c["small"] if f < 0.15 else c["quarter"] if f < 0.30 else c["third"] if f < 0.40
                else c["half"] if f < 0.60 else c["most"] if f <= 0.90 else c["all"])

    def portion_phrase(f: float) -> str:
        p = P["portion"]
        return (p["little"] if f < 0.15 else p["fifth"] if f < 0.25 else p["quarter"] if f < 0.30
                else p["third"] if f < 0.40 else p["half"] if f < 0.60 else p["most"] if f <= 0.90
                else p["almost_all"])

    def conf(word: str) -> str:
        return P["confidence"].format(conf=P["conf"].get(word, word))

    S = P["sentences"]

    def full(key: str, c, f, **kw) -> str:
        return S[key].format(label=c.label, loc=c.loc, **kw) + " " + conf(f.confidence)

    def c1(f, c):
        edges = f.measurements["edges"]
        names = list(edges)
        edge_txt = P["and"].join(P["edge"][e] for e in names)
        worst = max(names, key=lambda k: edges[k])
        dim = P["dim"]["width" if worst in ("left", "right") else "height"]
        return (S["c1_head"].format(label=c.label, edges=edge_txt),
                full("c1", c, f, edges=edge_txt, portion=portion_phrase(edges[worst]), dim=dim))

    def c2(f, c):
        lower, lower_loc = c.other(f.element_ids[1])
        cov = coverage_phrase(f.measurements["coverage"])
        tail = S["c2_tail_text"] if f.measurements["lower_is_text"] else S["c2_tail_other"]
        return (S["c2_head"].format(label=c.label, cov=cov, lower=lower),
                full("c2", c, f, cov=cov, lower=lower, lower_loc=lower_loc, tail=tail))

    def c3(f, c):
        edge = f.measurements["edge"]
        dim = P["dim"]["height" if edge == "bottom" else "width"]
        amount = f.measurements["amount"]
        by = (S["c3_by_whole"].format(dim=dim) if amount >= 1
              else S["c3_by"].format(portion=portion_phrase(amount), dim=dim))
        return (S["c3_head"].format(label=c.label),
                full("c3", c, f, edge=P["edge"][edge], by=by))

    def c4(f, c):
        ratio = f.measurements["ratio"]
        wide = f.measurements["direction"] == "wide"
        r = ratio if wide else 1 / ratio
        v = "wide" if wide else "tall"
        return (S[f"c4_head_{v}"].format(label=c.label), full(f"c4_{v}", c, f, r=f"{r:.1f}"))

    def c5(f, c):
        return (S["c5_head"].format(label=c.label), full("c5", c, f, dpi=f.measurements["dpi"]))

    def c6(f, c):
        v = "hard" if f.severity == "visible" else "maybe"
        return (S["c6_head"].format(label=c.label),
                full(f"c6_{v}", c, f, size=f.measurements["size"]))

    def c7(f, c):
        m = f.measurements
        return (S["c7_head"].format(label=c.label),
                full("c7", c, f, ratio=f"{m['ratio']:.1f}", need=f"{m['need']:g}"))

    def c8(f, c):
        dx, dy, others = f.measurements["dx"], f.measurements["dy"], f.measurements["others"]
        if abs(dy) >= abs(dx):
            direction = "lower" if dy > 0 else "higher"
            share = abs(dy) / c.deck.slide_h
        else:
            direction = "right" if dx > 0 else "left"
            share = abs(dx) / c.deck.slide_w
        amount = "slightly" if share < 0.03 else "noticeably" if share < 0.10 else "much"
        kw = dict(others=others, amount=P["amount"][amount], direction=P["direction"][direction])
        return S["c8_head"].format(**kw), full("c8", c, f, **kw)

    def c9(f, c):
        font = f'"{f.measurements["font"]}"'  # names from the deck stay quoted
        main = f.measurements["main_font"]
        main = P["theme_font"] if main == "the theme font" else f'"{main}"'
        return (S["c9_head"].format(label=c.label, font=font),
                full("c9", c, f, font=font, main=main))

    def c10(f, c):
        kind = f.measurements["kind"]
        if kind == "empty":
            key = "c10_empty_visible" if f.severity == "visible" else "c10_empty_minor"
            return S["c10_empty_head"].format(label=c.label), full(key, c, f)
        if kind in ("no_title", "offslide_title", "tiny"):
            return S[f"c10_{kind}_head"].format(label=c.label), full(f"c10_{kind}", c, f)
        return S["c10_off_head"].format(label=c.label), full("c10_off", c, f)

    def c11(f, c):
        lower, lower_loc = c.other(f.element_ids[1])
        return (S["c11_head"].format(label=c.label, lower=lower),
                full("c11", c, f, lower=lower, lower_loc=lower_loc))

    COPY = {"C1": c1, "C2": c2, "C3": c3, "C4": c4, "C5": c5, "C6": c6, "C7": c7,
            "C8": c8, "C9": c9, "C10": c10, "C11": c11}

    def grouped_entry(check: str) -> tuple[str, str]:
        head, body = P["grouped"][check]
        return head, body + " " + P["confidence"].format(conf="{conf}")

    GROUPED = {k: grouped_entry(k) for k in P["grouped"]}
    FALLBACK = (P["fallback"][0], P["fallback"][1] + " " + P["confidence"].format(conf="{conf}"))

    def intent_sentence(m: dict) -> str:
        pct = min(99, round(m["intent_p"] * 100))
        n = m.get("intent_repeats", 0)
        reasons = [P["intent_reasons"][c].format(n=n) for c in m.get("intent_reasons", [])
                   if c in P["intent_reasons"]] or [P["intent_no_reason"]]
        return P["intent_sentence"].format(pct=pct, reasons=P["and"].join(reasons))

    def min_size(f, el) -> str:
        sizes = f.fix.params["sizes"]
        shown = [z for (chars, _), z in zip(el.paragraphs, sizes) if chars > 0] or sizes
        return str(int(min(shown)))

    FX = P["fix"]

    def fix_label(f, label, el):
        if f.fix is None:
            return None
        k = f.fix.kind
        if k == "F1":
            return FX["F1_scaled" if f.fix.params.get("scaled") else "F1"] + " " + FX["safe"]
        if k in ("F2", "F3"):
            return FX[k] + " " + FX["safe"]
        if k == "F4":
            return FX["F4"].format(label=label) + " " + FX["safe"]
        if k == "F5":
            font = f.fix.params.get("font")
            text = FX["F5"].format(font=font) if font else FX["F5_theme"]
            return text + " " + FX["check"]
        if k == "F6":
            parts = [FX["F6"].format(label=label)]
            if f.fix.params["scale"] < 1.0:
                parts.append(FX["F6_shrink"].format(pct=round(f.fix.params["scale"] * 100)))
            if f.fix.params.get("reshaped"):
                parts.append(FX["F6_reshape"])
            return " ".join(parts) + " " + FX["check"]
        if k == "F7":
            return FX["F7"].format(size=min_size(f, el)) + " " + FX["check"]
        return None

    LOG = P["log"]

    def change_log(f, label, el):
        if f.fix is None:
            return None
        n, k = f.slide_index, f.fix.kind
        prefix = P["slide"].format(n=n) + ": "
        if k == "F1":
            body = LOG["F1_scaled" if f.fix.params.get("scaled") else "F1"].format(label=label)
        elif k == "F2":
            new = Rect.from_list(f.fix.params["frame"])
            if new.w != el.frame.w:
                change = "narrower" if new.w < el.frame.w else "wider"
            else:
                change = "taller" if new.h > el.frame.h else "shorter"
            body = LOG["F2"].format(label=label, change=LOG["change"][change]) + LOG["F2_centred"]
            body += LOG["end"]
        elif k == "F3":
            body = LOG["F3"]
        elif k == "F4":
            body = LOG["F4"].format(label=label)
        elif k == "F5":
            font = f.fix.params.get("font")
            body = LOG["F5"].format(label=label, font=font) if font else LOG["F5_theme"].format(label=label)
        elif k == "F6":
            parts = [LOG["F6"].format(label=label)]
            if f.fix.params["scale"] < 1.0:
                parts.append(LOG["F6_shrink"].format(pct=round(f.fix.params["scale"] * 100)))
            if f.fix.params.get("reshaped"):
                parts.append(LOG["F6_reshape"])
            body = " ".join(parts)
        elif k == "F7":
            body = LOG["F7"].format(label=label, size=min_size(f, el))
        else:
            return None
        return prefix + body

    def slide_prefix(n: int, hidden: bool) -> str:
        return P["slide_hidden" if hidden else "slide"].format(n=n)

    def compare_alt(n: int, logs: list[str]) -> str:
        prefix = P["slide"].format(n=n) + ": "
        parts = [(x[len(prefix):] if x.startswith(prefix) else x).rstrip(". ") for x in logs]
        return P["compare_alt"].format(n=n, changes="; ".join(parts))

    def size_word(share: float) -> str:
        z = P["map"]["size"]
        return (z["small"] if share < 0.05 else z["medium"] if share < 0.25
                else z["large"] if share < 0.60 else z["most"])

    def slide_map(slide, deck) -> list[str]:
        rect = deck.slide_rect
        band = 0.10 * rect.h

        def key(e):
            cx, cy = e.bbox.center
            return (int(cy // band), cx)

        lines = []
        for e in sorted(slide.elements, key=key):
            label = element_label(e, slide)
            b = e.bbox
            if (b.intersect(rect) is None and not rect.contains(b)
                    and (b.right < rect.x or b.x > rect.right or b.bottom < rect.y or b.y > rect.bottom)):
                lines.append(P["map"]["off"].format(label=label))
                continue
            share = b.area / rect.area if rect.area else 0
            lines.append(P["map"]["line"].format(label=label, loc=grid_location(b, rect),
                                                 size=size_word(share)))
        if slide.skipped_shapes:
            lines.append(P["map"]["skipped"].format(n=len(slide.skipped_shapes)))
        return lines

    def marked_sentence() -> str:
        return P["marked"]

    def rolled_reason(reason: str) -> str:
        return P["rolled"].get(reason, reason)

    def conf_word(word: str) -> str:
        return P["conf"].get(word, word)

    return {
        "COPY": COPY, "GROUPED": GROUPED, "FALLBACK": FALLBACK,
        "INTENT_GROUPED": P["intent_grouped"], "intent_sentence": intent_sentence,
        "marked_sentence": marked_sentence, "fix_label": fix_label, "change_log": change_log,
        "grid_location": grid_location, "element_label": element_label, "slide_map": slide_map,
        "slide_prefix": slide_prefix, "compare_alt": compare_alt,
        "CENTRED_SUFFIX": LOG["F2_centred"], "rolled_reason": rolled_reason, "conf_word": conf_word,
    }
