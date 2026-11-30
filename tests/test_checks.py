import pytest
from tests.groundtruth import load_expected, match
from slideproof.loader import load_deck
from slideproof.checks import run_checks
from slideproof.fixes.geometry import pull_on_slide, restore_proportions
from slideproof.units import Rect, inches

SLIDE = Rect(0, 0, 12192000, 6858000)

def test_demo_deck_c1_c4_match_ground_truth(demo_deck):
    deck = load_deck(demo_deck[0])
    found = [f for f in run_checks(deck, None) if f.check_id in {"C1", "C4"}]
    tp, fp, missed = match(found, deck, load_expected(demo_deck[1], {"C1", "C4"}))
    assert (len(fp), len(missed)) == (0, 0) and len(tp) == 2

def test_c1_agenda_box_measurements(demo_deck):
    deck = load_deck(demo_deck[0])
    f = next(f for f in run_checks(deck, None) if f.check_id == "C1")
    assert f.severity == "visible" and abs(f.measurements["edges"]["right"] - 0.20) < 0.02
    assert f.fix.kind == "F1" and f.fix.safety == "safe"

def test_c1_on_4_3_slide(tiny_deck):
    deck = load_deck(tiny_deck([{"kind": "textbox", "name": "b", "x": 8, "y": 1, "w": 4, "h": 1, "text": "hi"}],
                               slide_w=inches(10), slide_h=inches(7.5)))
    f = run_checks(deck, None)[0]
    assert f.check_id == "C1" and abs(f.measurements["outside"] - 0.5) < 0.01

def test_c1_ignores_full_bleed_background(demo_deck):
    deck = load_deck(demo_deck[0])
    assert not [f for f in run_checks(deck, None) if f.slide_index == 8 and f.check_id == "C1"]

def test_c4_logo_not_flagged_and_photo_ratio(demo_deck):
    deck = load_deck(demo_deck[0])
    c4 = [f for f in run_checks(deck, None) if f.check_id == "C4"]
    assert len(c4) == 1 and round(c4[0].measurements["ratio"], 1) == 1.6
    assert c4[0].measurements["direction"] == "wide"

def test_pull_on_slide_translates_with_margin():
    new, scaled = pull_on_slide(Rect(inches(10.13), inches(1.5), inches(4), inches(3)),
                                Rect(inches(10.13), inches(1.5), inches(4), inches(3)), SLIDE, rotated=False)
    assert not scaled and new.right == SLIDE.w - inches(0.2) and new.w == inches(4)

def test_pull_on_slide_scales_oversized():
    big = Rect(0, 0, inches(20), inches(5))
    new, scaled = pull_on_slide(big, big, SLIDE, rotated=False)
    assert scaled and new.w == SLIDE.w - 2 * inches(0.2) and abs(new.w / new.h - 4.0) < 0.01

def test_pull_on_slide_rotated_needing_scale_returns_none():
    big = Rect(0, 0, inches(20), inches(5))
    assert pull_on_slide(big, big, SLIDE, rotated=True) is None

def test_restore_proportions_keeps_centre_and_shrinks_stretched_side():
    r = restore_proportions(Rect(0, 0, 1600, 600), 800 / 600)
    assert r.w == 800 and r.h == 600 and r.center == (800, 300)
    tall = restore_proportions(Rect(0, 0, 600, 1600), 800 / 600)
    assert tall.w == 600 and tall.h == 450 and tall.center == (300, 800)


@pytest.mark.parametrize("frame,aspect", [
    (Rect(100, 50, 1600, 600), 4 / 3), (Rect(10, 10, 600, 1600), 4 / 3),
    (Rect(0, 0, 1000, 999), 1.0), (Rect(5, 7, 1001, 333), 0.37)])
def test_restore_proportions_result_inside_original_frame(frame, aspect):
    r = restore_proportions(frame, aspect)
    assert frame.contains(r) and r.w * r.h <= frame.w * frame.h
    assert abs(r.w / r.h - aspect) < 0.01


def _pic(name, x, y, w, h):
    return dict(kind="picture", name=name, x=x, y=y, w=w, h=h, px=(400, 300))


def test_c1_picture_37_percent_off_corner_is_visible_with_f1(tiny_deck):
    # 4x3 in picture: 3.6 of 4 in and 2.1 of 3 in stay on the slide => 63% visible
    deck = load_deck(tiny_deck([_pic("diagram", 6.4, 5.4, 4, 3)],
                               slide_w=inches(10), slide_h=inches(7.5)))
    f = next(f for f in run_checks(deck, None) if f.check_id == "C1")
    assert abs(f.measurements["outside"] - 0.37) < 0.02
    assert f.severity == "visible" and f.fix and f.fix.kind == "F1"


def test_c1_full_width_banner_bleeding_off_top_not_flagged(tiny_deck):
    deck = load_deck(tiny_deck([_pic("banner", 0, -0.5, 13.333, 1.5)]))
    assert not [f for f in run_checks(deck, None) if f.check_id == "C1"]


def _shape_deck(tmp_path, text, x=8.0):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(7.5)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    sh = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2), Inches(4), Inches(3))
    if text:
        sh.text_frame.text = text
    p = tmp_path / "shape.pptx"
    prs.save(p)
    return load_deck(p)


def test_c1_textless_shape_cut_by_edge_is_minor_but_shape_with_text_is_visible(tmp_path):
    # Template check (2026-11-30): artwork drawn as a shape and cut by the slide edge (Yellow Idea's
    # half-donut) is a design bleed. A shape that carries text, or a picture, keeps its severity.
    (art,) = [f for f in run_checks(_shape_deck(tmp_path, None), None) if f.check_id == "C1"]
    assert art.severity == "minor" and abs(art.measurements["outside"] - 0.5) < 0.01
    (labelled,) = [f for f in run_checks(_shape_deck(tmp_path, "Budget"), None) if f.check_id == "C1"]
    assert labelled.severity == "visible"
