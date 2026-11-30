import hashlib

import pytest
from pptx import Presentation

from slideproof.checks import run_checks
from slideproof.fixes import apply_fixes
from slideproof.fixes.writer import set_frame
from slideproof.loader import load_deck
from slideproof.units import Rect


def _elem(deck, name):
    return next(e for s in deck.slides for e in s.elements if e.name == name)


def test_apply_f1_f2_to_copy(demo_deck, tmp_path):
    src = demo_deck[0]
    before = hashlib.sha256(src.read_bytes()).hexdigest()
    fixes = [f.fix for f in run_checks(load_deck(src), None) if f.fix and f.fix.kind in ("F1", "F2")]
    assert {f.kind for f in fixes} == {"F1", "F2"}
    out = tmp_path / "sub" / "demo (checked).pptx"
    applied = apply_fixes(src, out, fixes)
    assert [f.kind for f in applied] == ["F2", "F1"]
    reloaded = load_deck(out)
    f1 = next(f for f in fixes if f.kind == "F1")
    assert _elem(reloaded, "agenda-box").frame == Rect.from_list(f1.params["frame"])
    photo = _elem(reloaded, "team-photo").frame
    assert abs(photo.w / photo.h - 800 / 600) / (800 / 600) < 0.01
    assert hashlib.sha256(src.read_bytes()).hexdigest() == before


def test_apply_refuses_to_overwrite_original(demo_deck):
    with pytest.raises(ValueError):
        apply_fixes(demo_deck[0], demo_deck[0], [])


def test_set_frame_on_inherited_placeholder(demo_deck, tmp_path):
    deck = load_deck(demo_deck[0])
    slide = deck.slides[1]
    title = next(e for e in slide.elements if e.name == "slide-title")
    new = Rect(1000000, 500000, 5000000, 800000)
    out = tmp_path / "t.pptx"
    prs = Presentation(str(demo_deck[0]))
    set_frame(prs, title.slide_id, title.shape_id, new)
    prs.save(str(out))
    assert _elem(load_deck(out), "slide-title").frame == new
    with pytest.raises(KeyError):
        set_frame(prs, title.slide_id, 99999, new)


def test_f4_deletes_shape(demo_deck, tmp_path):
    deck = load_deck(demo_deck[0])
    f4 = [f.fix for f in run_checks(deck, None) if f.fix and f.fix.kind == "F4"]
    assert len(f4) == 1
    before = hashlib.sha256(demo_deck[0].read_bytes()).hexdigest()
    out = tmp_path / "c.pptx"
    assert [f.kind for f in apply_fixes(demo_deck[0], out, f4)] == ["F4"]
    assert "stray-box" not in {e.name for e in load_deck(out).slides[7].elements}
    assert hashlib.sha256(demo_deck[0].read_bytes()).hexdigest() == before


def test_delete_shape_missing_raises(demo_deck):
    from slideproof.fixes.writer import delete_shape
    prs = Presentation(demo_deck[0])
    with pytest.raises(KeyError):
        delete_shape(prs, prs.slides[0].slide_id, 99999)


def test_set_font_keeps_size_bold_italic(tmp_path):
    from pptx.util import Inches, Pt
    from slideproof.fixes.writer import set_font
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = "hi"; r.font.name = "Georgia"; r.font.size = Pt(20); r.font.bold = True; r.font.italic = True
    set_font(prs, s.slide_id, tb.shape_id, None, "Georgia")
    assert r.font.name is None and r.font.size == Pt(20) and r.font.bold and r.font.italic
    assert "latin" not in r._r.xml
    set_font(prs, s.slide_id, tb.shape_id, "Arial", None)  # from None: runs with no explicit font
    assert r.font.name == "Arial"
    with pytest.raises(KeyError):
        set_font(prs, s.slide_id, 9999, None, "Georgia")


def test_set_paragraph_sizes_per_paragraph():
    from pptx.util import Inches, Pt
    from slideproof.fixes.writer import set_paragraph_sizes
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    tf = tb.text_frame
    tf.text = "one"
    p2 = tf.add_paragraph()
    for t in ("two a", "two b"):
        r = p2.add_run(); r.text = t; r.font.size = Pt(30); r.font.bold = True
    set_paragraph_sizes(prs, s.slide_id, tb.shape_id, [19, 15.5])
    assert [r.font.size for r in tf.paragraphs[0].runs] == [Pt(19)]
    assert [r.font.size for r in tf.paragraphs[1].runs] == [Pt(15.5)] * 2
    assert tf.paragraphs[1].runs[0].font.bold
    with pytest.raises(KeyError):
        set_paragraph_sizes(prs, s.slide_id, 9999, [12])
    with pytest.raises(KeyError):
        set_paragraph_sizes(prs, 99999, tb.shape_id, [12])


def test_f7_copy(tiny_deck):
    from slideproof.describe import describe
    from slideproof.findings import Finding, Fix
    from slideproof.loader import load_deck
    deck = load_deck(tiny_deck([{"kind": "textbox", "name": "box", "x": 1, "y": 1, "w": 4, "h": 2,
                                 "text": "Lots"}]))
    el = deck.slides[0].elements[0]
    f = Finding("C3", 1, el.slide_id, (el.id,), "visible", "likely", 0.2,
                {"edge": "bottom", "amount": 0.2}, Fix("F7", "confirm", el.id, {"sizes": [19.0, 9.0]}))
    el.paragraphs = [(4, 24.0), (0, 10.0)]  # the empty spacer does not set the minimum
    d = describe(f, deck)
    assert d.fix_label == "Make the text smaller to fit (down to 19 point). Check the result."
    assert d.change_log.startswith("Slide 1: text in ") and d.change_log.endswith(
        " made smaller to fit its box (now 19 point).")


def test_set_paragraph_sizes_empty_middle_and_count_mismatch():
    from pptx.util import Inches, Pt
    from slideproof.fixes.writer import set_paragraph_sizes
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    tf = tb.text_frame
    tf.text = "a"
    tf.add_paragraph()
    tf.add_paragraph().text = "c"
    set_paragraph_sizes(prs, s.slide_id, tb.shape_id, [19, 9, 15])
    assert not tf.paragraphs[1].runs
    assert tf.paragraphs[0].runs[0].font.size == Pt(19)
    assert tf.paragraphs[2].runs[0].font.size == Pt(15)
    with pytest.raises(KeyError):
        set_paragraph_sizes(prs, s.slide_id, tb.shape_id, [19, 9])


def test_f7_changes_only_sz_attributes(tmp_path):
    import re
    import zipfile
    from pptx.util import Inches, Pt
    from slideproof.findings import Fix
    src, dst = tmp_path / "a.pptx", tmp_path / "b.pptx"
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    tb.text_frame.text = "one"
    tb.text_frame.paragraphs[0].runs[0].font.size = Pt(24)
    tb.text_frame.add_paragraph().text = "two"
    prs.save(src)
    apply_fixes(src, dst, [Fix("F7", "confirm", f"s{s.slide_id}-sh{tb.shape_id}",
                               {"sizes": [19.0, 15.0]})])
    name = "ppt/slides/slide1.xml"
    a = zipfile.ZipFile(src).read(name).decode()
    b = zipfile.ZipFile(dst).read(name).decode()
    assert a != b
    # a run with no properties gains an rPr that holds only sz
    strip = lambda x: re.sub(r' sz="\d+"', "", x).replace("<a:rPr/>", "")
    assert strip(a) == strip(b)
    assert 'sz="1900"' in b and 'sz="1500"' in b
