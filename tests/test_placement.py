from slideproof.fixes.placement import MARGIN, find_placement
from slideproof.units import Rect, inches

SLIDE = Rect(0, 0, inches(13.333), inches(7.5))


def _r(x, y, w, h):
    return Rect(inches(x), inches(y), inches(w), inches(h))


def test_free_half_shifts_right_at_full_scale():
    mover = _r(4.0, 2.0, 4.0, 3.0)
    obstacles = [_r(0, 0, 6.0, 7.5)]  # left half is taken
    frame, scale = find_placement(mover, obstacles, SLIDE)
    assert scale == 1.0
    assert frame.y == mover.y and frame.w == mover.w and frame.h == mover.h
    assert frame.x >= inches(6.0) and frame.x < inches(6.0) + 91440 * 2


def test_full_slide_returns_none():
    assert find_placement(_r(4, 2, 4, 3), [SLIDE], SLIDE) is None


def test_result_is_clear_and_inside_margin():
    obstacles = [_r(0.5, 0.5, 5, 6), _r(6, 0.5, 3, 2), _r(6, 4.5, 3, 2.5)]
    frame, scale = find_placement(_r(3, 2, 5, 3), obstacles, SLIDE)
    assert frame.x >= MARGIN and frame.y >= MARGIN
    assert frame.right <= SLIDE.right - MARGIN and frame.bottom <= SLIDE.bottom - MARGIN
    assert all(frame.intersect(o) is None for o in obstacles)


def test_shrinks_when_only_a_small_gap_remains():
    obstacles = [_r(0, 0, 13.333, 3.0), _r(0, 4.3, 13.333, 3.2)]  # a 1.3 in band is free
    frame, scale = find_placement(_r(4, 3, 3, 1.8), obstacles, SLIDE)
    assert scale == 0.7 and frame.h == round(inches(1.8) * 0.7)


import time

import pytest

from slideproof.analysis import analyse
from slideproof.verify import export_and_verify


def _slide3_c2(a):
    return next(f for f in a.findings if f.check_id == "C2" and f.slide_index == 3)


def test_demo_slide3_c2_offers_f6(monkeypatch, tmp_path, demo_deck):
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))
    a = analyse(demo_deck[0], tmp_path / "a")
    f = _slide3_c2(a)
    assert f.fix is not None and f.fix.kind == "F6" and f.fix.safety == "confirm"
    assert f.fix.element_id == f.element_ids[0]


@pytest.mark.soffice
def test_demo_slide3_f6_resolves_overlap(tmp_path, demo_deck):
    a = analyse(demo_deck[0], tmp_path / "a")
    assert a.render.status == "ok"
    f = _slide3_c2(a)
    assert f.fix is not None and f.fix.kind == "F6"
    print("F6 frame", f.fix.params)
    r = export_and_verify(a, [f.fix], tmp_path / "out.pptx", tmp_path / "v")
    assert not r.rolled_back
    assert r.resolved == 1 and r.new_visible == 0


def test_find_placement_speed_on_busy_slide():
    obstacles = [_r(0.5 + (i % 4) * 3.1, 0.5 + (i // 4) * 2.4, 2.9, 2.2) for i in range(10)]
    t = time.perf_counter()
    for _ in range(40):
        find_placement(_r(4, 2, 5, 3), obstacles, SLIDE)
    assert time.perf_counter() - t < 20


def test_f6_copy(monkeypatch, tmp_path, demo_deck):
    import dataclasses
    from slideproof.describe import describe
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))
    a = analyse(demo_deck[0], tmp_path / "a")
    f = _slide3_c2(a)
    d = describe(f, a.deck)
    assert d.fix_label.startswith("Move the ") and d.fix_label.endswith("no longer covers anything. Check the result.")
    assert d.change_log.startswith("Slide 3: ") and d.change_log.endswith("no longer covers other content.")
    small = dataclasses.replace(f, fix=dataclasses.replace(f.fix, params={**f.fix.params, "scale": 0.8}))
    d = describe(small, a.deck)
    assert d.fix_label.endswith("anything, and shrink it to 80%. Check the result.")
    assert d.change_log.endswith("content and shrunk to 80%.")
