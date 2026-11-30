"""F6: find a free spot for a picture or shape that covers other content (spec §9.1)."""
from __future__ import annotations

from slideproof.units import EMU_PER_INCH, Rect

MARGIN = 182880          # 0.2 in: keep clear of the slide edge
STEP = 91440             # 0.1 in grid
SCALES = (1.0, 0.9, 0.8, 0.7)


def find_placement(mover: Rect, obstacles: list[Rect], slide: Rect) -> tuple[Rect, float] | None:
    """The cheapest valid frame for `mover` and its scale, or None when nothing fits.

    Candidates sit on a 0.1 in grid at scales 1.0, 0.9, 0.8 and 0.7 (aspect ratio kept, scaled
    about the original centre). Valid means inside the slide inset by 0.2 in and touching no
    obstacle. Cost is the centre displacement plus twice the shrink times the longer side, both
    in inches. Ties go to the first by (scale descending, y, x)."""
    ux0, uy0 = slide.x + MARGIN, slide.y + MARGIN
    ux1, uy1 = slide.right - MARGIN, slide.bottom - MARGIN
    cx, cy = mover.center
    longer = max(mover.w, mover.h) / EMU_PER_INCH
    obs = [(o.x, o.y, o.right, o.bottom) for o in obstacles if o.w > 0 and o.h > 0]
    best: tuple[float, Rect, float] | None = None
    for scale in SCALES:
        w, h = round(mover.w * scale), round(mover.h * scale)
        if w <= 0 or h <= 0 or w > ux1 - ux0 or h > uy1 - uy0:
            continue
        shrink_cost = 2 * (1 - scale) * longer
        if best is not None and shrink_cost >= best[0]:
            continue  # cannot beat the best so far (displacement is never negative)
        # only obstacles reaching the usable area matter
        relevant = [o for o in obs if o[2] > ux0 and o[0] < ux1 and o[3] > uy0 and o[1] < uy1]
        # centre displacement along y is separable from x: compute per row/column once
        ys = range(uy0, uy1 - h + 1, STEP)
        xs = range(ux0, ux1 - w + 1, STEP)
        dxs = {x: (x + w / 2 - cx) / EMU_PER_INCH for x in xs}
        for y in ys:
            dy = (y + h / 2 - cy) / EMU_PER_INCH
            dy2 = dy * dy
            yb = y + h
            row = [o for o in relevant if o[1] < yb and o[3] > y]  # obstacles in this band
            for x in xs:
                cost = shrink_cost + (dxs[x] * dxs[x] + dy2) ** 0.5
                if best is not None and cost >= best[0]:
                    continue
                xr = x + w
                for o in row:
                    if o[0] < xr and o[2] > x:
                        break
                else:
                    best = (cost, Rect(x, y, w, h), scale)
    return None if best is None else (best[1], best[2])
