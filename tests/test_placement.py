import time
from io import BytesIO

import pytest
from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from slideproof.analysis import analyse
from slideproof.checks.distortion import check_distortion
from slideproof.checks.overlap import check_overlap, f6_fix
from slideproof.fixes import apply_fixes
from slideproof.fixes.placement import MARGIN, find_placement
from slideproof.loader import load_deck
from slideproof.units import Rect, inches
from slideproof.verify import export_and_verify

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
    assert time.perf_counter() - t < 3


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
    assert d.fix_label.endswith("anything and shrink it to 80%. Check the result.")
    assert d.change_log.endswith("content and shrunk to 80%.")


# ---- check-level behaviour -------------------------------------------------------------

def _png():
    b = BytesIO(); Image.new("RGB", (400, 300), (200, 80, 80)).save(b, "PNG"); b.seek(0); return b


def _text(s, x=0.5, y=1.0, w=7, h=4.5):
    tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    tf.word_wrap = True
    for i in range(6):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.text = f"Line {i} with enough words to fill the box width"
        para.runs[0].font.size = Pt(24)


def _deck(tmp_path, build):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    build(s)
    p = tmp_path / "f6.pptx"; prs.save(p)
    return p, load_deck(p)


def _pic_over_text(s, x=0.5, y=2.5, w=4, h=3):
    _text(s)
    return s.shapes.add_picture(_png(), Inches(x), Inches(y), Inches(w), Inches(h))


def _c2(deck):
    return next(f for f in check_overlap(deck, None))


def _mover_frame(deck):
    return Rect.from_list(_c2(deck).fix.params["frame"])


def test_picture_over_text_offers_f6(tmp_path):
    _, d = _deck(tmp_path, lambda s: _pic_over_text(s))
    f = _c2(d)
    assert f.fix.kind == "F6" and f.fix.element_id == f.element_ids[0]


def test_outlined_empty_shape_is_an_obstacle(tmp_path):
    def build(s):
        _pic_over_text(s, w=4, h=2)
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.2), Inches(5.4), Inches(5), Inches(2))
        r.fill.background(); r.line.width = Pt(2); r.line.color.rgb = RGBColor(0, 0, 0)
    _, d = _deck(tmp_path, build)
    frame = _mover_frame(d)
    assert frame.intersect(Rect(inches(0.2), inches(5.4), inches(5), inches(2))) is None


def test_without_the_outline_the_spot_is_used(tmp_path):
    _, d = _deck(tmp_path, lambda s: _pic_over_text(s, w=4, h=2))
    assert _mover_frame(d).y >= inches(5.4)


def test_line_is_an_obstacle(tmp_path):
    def build(s):
        _pic_over_text(s, w=4, h=2)
        s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.3), Inches(5.8), Inches(13), Inches(5.8))
    _, d = _deck(tmp_path, build)
    frame = _mover_frame(d)
    assert not (frame.y < inches(5.8) < frame.bottom)


def _only_mover(d):
    s = d.slides[0]
    return s, next(e for e in s.elements if e.kind == "picture")


def test_no_fix_for_background_group_rotated_unfixable_or_text(tmp_path):
    def build(s):
        _pic_over_text(s)
    _, d = _deck(tmp_path, build)
    s, pic = _only_mover(d)
    assert f6_fix(d, s, pic) is not None
    import dataclasses
    assert f6_fix(d, s, dataclasses.replace(pic, rotation=10.0)) is None
    assert f6_fix(d, s, dataclasses.replace(pic, fixable=False)) is None
    assert f6_fix(d, s, dataclasses.replace(pic, group_id="g1")) is None
    shape_text = dataclasses.replace(pic, kind="shape", filled=True, text="Caption")
    assert f6_fix(d, s, shape_text) is None
    bg = dataclasses.replace(pic, z=-1, bbox=Rect(0, 0, d.slide_rect.w, d.slide_rect.h),
                             frame=Rect(0, 0, d.slide_rect.w, d.slide_rect.h))
    s.elements.append(bg)
    assert f6_fix(d, s, bg) is None


def test_no_fix_when_the_slide_is_full(tmp_path):
    def build(s):
        pic = _pic_over_text(s)
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        r.fill.solid()
        # send the cover rectangle behind the picture
        s.shapes._spTree.remove(r._element); s.shapes._spTree.insert(2, r._element)
    _, d = _deck(tmp_path, build)
    s, pic = _only_mover(d)
    assert f6_fix(d, s, pic) is None


def test_mover_is_not_its_own_obstacle(tmp_path):
    def build(s):
        s.shapes.add_picture(_png(), Inches(4.5), Inches(2.5), Inches(4), Inches(3))
        for x, y, w, h in [(0, 0, 13.333, 2.5), (0, 5.5, 13.333, 2.0), (0, 2.5, 4.5, 3), (8.5, 2.5, 4.833, 3)]:
            r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
            r.fill.solid()
    _, d = _deck(tmp_path, build)
    s, pic = _only_mover(d)
    fix = f6_fix(d, s, pic)
    assert fix is not None and fix.params["frame"] == pic.frame.as_list() and fix.params["scale"] == 1.0


def test_obstacle_partly_off_the_slide_is_clipped_not_dropped(tmp_path):
    def build(s):
        s.shapes.add_picture(_png(), Inches(10), Inches(2), Inches(2), Inches(1.5))
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(11), 0, Inches(5), Inches(7.5))
        r.fill.solid()
    _, d = _deck(tmp_path, build)
    s, pic = _only_mover(d)
    fix = f6_fix(d, s, pic)
    assert fix is not None
    assert Rect.from_list(fix.params["frame"]).right <= inches(11)


def test_f6_keeps_f2_proportions(tmp_path, monkeypatch):
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))

    def build(s):
        _text(s)
        s.shapes.add_picture(_png(), Inches(0.5), Inches(2.5), Inches(7), Inches(2))  # 4:3 picture stretched
    p, d = _deck(tmp_path, build)
    f2 = check_distortion(d, None)[0].fix
    f6 = _c2(d).fix
    assert f2.kind == "F2" and f6.kind == "F6"
    out = tmp_path / "out.pptx"
    apply_fixes(p, out, [f6, f2])
    pic = next(e for e in load_deck(out).slides[0].elements if e.kind == "picture")
    assert abs(pic.frame.w / pic.frame.h - 4 / 3) < 0.03
    a = analyse(p, tmp_path / "a")
    fixes = [f.fix for f in a.findings if f.fix and f.fix.kind in ("F2", "F6")]
    r = export_and_verify(a, fixes, tmp_path / "o2.pptx", tmp_path / "v")
    assert not r.rolled_back


def test_f6_reshaped_flag_and_copy(tmp_path):
    from slideproof.describe import describe

    def build(s):
        _text(s)
        s.shapes.add_picture(_png(), Inches(0.5), Inches(2.5), Inches(7), Inches(2))
    p, d = _deck(tmp_path, build)
    f6 = _c2(d)
    assert f6.fix.params.get("reshaped") is True
    ds = describe(f6, d)
    pct = round(f6.fix.params["scale"] * 100)
    if f6.fix.params["scale"] < 1:
        assert ds.fix_label.endswith(f"no longer covers anything, shrink it to {pct}% and restore its "
                                     "natural shape. Check the result.")
        assert ds.change_log.endswith(f", shrunk to {pct}% and restored to its natural shape.")
    else:
        assert ds.fix_label.endswith("no longer covers anything and restore its natural shape. "
                                     "Check the result.")
        assert ds.change_log.endswith(" and restored to its natural shape.")


def test_f6_without_f2_is_not_reshaped(monkeypatch, tmp_path, demo_deck):
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))
    a = analyse(demo_deck[0], tmp_path / "a")
    f = _slide3_c2(a)
    assert "reshaped" not in f.fix.params
