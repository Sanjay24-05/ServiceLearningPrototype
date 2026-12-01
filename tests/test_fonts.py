from pptx import Presentation
from pptx.util import Inches

from slideproof.checks.fonts import check_fonts
from slideproof.describe import describe
from slideproof.loader import load_deck


def _deck(tmp_path, boxes):
    """boxes: list of (slide_no, text, font_name_or_None)."""
    prs = Presentation()
    blank = prs.slide_layouts[6]
    slides = {}
    for n, text, font in boxes:
        s = slides.get(n) or slides.setdefault(n, prs.slides.add_slide(blank))
        tf = s.shapes.add_textbox(Inches(1), Inches(1 + len(s.shapes)), Inches(6), Inches(1)).text_frame
        tf.text = text
        if font:
            tf.paragraphs[0].runs[0].font.name = font
    p = tmp_path / "f.pptx"; prs.save(p)
    return load_deck(p)


LONG = "This sentence is long enough to dominate the character count of the deck. " * 3


def test_demo_budget_note_font(demo_deck):
    d = load_deck(demo_deck[0])
    fs = check_fonts(d, None)
    assert [d.element(f.element_ids[0]).name for f in fs] == ["budget-note"]
    f = fs[0]
    assert f.severity == "minor" and f.measurements["font"] == "Georgia"
    assert describe(f, d).headline.endswith("uses Georgia, a font used almost nowhere else")
    assert "mainly uses the theme font" in describe(f, d).full


def test_theme_font_never_stray(tmp_path):
    # Mostly an explicit font; a little theme-font text must not be called stray (Review Focus 4).
    d = _deck(tmp_path, [(1, LONG, "Arial"), (2, LONG, "Arial"), (3, "Small note", None)])
    assert check_fonts(d, None) == []


def test_explicit_theme_font_counts_as_theme(tmp_path):
    # "Calibri" is the default template's theme font: setting it explicitly is not a stray font.
    d = _deck(tmp_path, [(1, LONG, None), (2, LONG, None), (3, "Small note", "Calibri")])
    assert check_fonts(d, None) == []


def test_symbol_font_ignored(tmp_path):
    d = _deck(tmp_path, [(1, LONG, None), (2, LONG, None), (3, "x", "Wingdings")])
    assert check_fonts(d, None) == []


def test_stray_font_flagged(tmp_path):
    d = _deck(tmp_path, [(1, LONG, None), (2, LONG, None), (3, "Pasted from elsewhere", "Comic Sans MS")])
    fs = check_fonts(d, None)
    assert len(fs) == 1 and fs[0].measurements["font"] == "Comic Sans MS"


def test_theme_font_reference_is_theme(tmp_path):
    # Review issue 5: "+mn-lt" / "+mj-lt" mean "the theme's body/heading font".
    d = _deck(tmp_path, [(1, LONG, None), (2, LONG, None), (3, "Pasted note", "+mn-lt")])
    assert check_fonts(d, None) == []


def test_f5_theme_font_fix_on_demo(demo_deck, tmp_path):
    from slideproof.fixes import apply_fixes
    d = load_deck(demo_deck[0])
    f = check_fonts(d, None)[0]
    assert (f.fix.kind, f.fix.safety, f.fix.params) == ("F5", "confirm", {"font": None, "from": "Georgia"})
    out = tmp_path / "o.pptx"
    apply_fixes(demo_deck[0], out, [f.fix])
    e = next(e for s in load_deck(out).slides for e in s.elements if e.name == "budget-note")
    assert e.runs and all(r.font is None for r in e.runs)
    assert all(r.size_pt == 24 for r in e.runs)


def test_f5_explicit_main_font(tmp_path):
    d = _deck(tmp_path, [(1, LONG, "Arial"), (2, LONG, "Arial"), (3, "Small note", "Georgia")])
    f = check_fonts(d, None)[0]
    assert f.fix.params == {"font": "Arial", "from": "Georgia"}
    desc = describe(f, d)
    assert desc.fix_label == "Change it to Arial. Check the result."
    assert desc.change_log.endswith("now uses Arial.")
    from slideproof.fixes import apply_fixes
    out = tmp_path / "o.pptx"
    apply_fixes(d.path, out, [f.fix])
    e = next(e for e in load_deck(out).slides[2].elements if e.text == "Small note")
    assert [r.font for r in e.runs] == ["Arial"]


def test_f5_verifies_on_demo(monkeypatch, demo_deck, tmp_path):
    from slideproof.analysis import analyse
    from slideproof.verify import export_and_verify
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))
    a = analyse(demo_deck[0], tmp_path / "a")
    f5 = [f.fix for f in a.findings if f.fix and f.fix.kind == "F5"]
    assert len(f5) == 1
    r = export_and_verify(a, f5, tmp_path / "c.pptx", tmp_path / "v")
    assert r.resolved == 1 and not r.rolled_back
    assert not [f for f in r.final.findings if f.check_id == "C9"]


def test_f5_describe_labels(demo_deck):
    d = load_deck(demo_deck[0])
    desc = describe(check_fonts(d, None)[0], d)
    assert desc.fix_label == "Change it to the theme font. Check the result."
    assert desc.change_log.endswith("now uses the theme font.")


def test_f5_changes_only_the_stray_runs(tmp_path):
    from slideproof.fixes import apply_fixes
    prs = Presentation()
    blank = prs.slide_layouts[6]
    for _ in range(2):
        s = prs.slides.add_slide(blank)
        tf = s.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(1)).text_frame
        tf.text = LONG
        tf.paragraphs[0].runs[0].font.name = "Arial"
    s = prs.slides.add_slide(blank)
    p = s.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(1)).text_frame.paragraphs[0]
    for text, font in (("Georgia bit ", "Georgia"), ("", "Wingdings"), (" main bit", "Arial")):
        r = p.add_run(); r.text = text; r.font.name = font
    path = tmp_path / "m.pptx"; prs.save(path)
    d = load_deck(path)
    fs = [f for f in check_fonts(d, None) if f.fix]
    assert len(fs) == 1 and fs[0].fix.params == {"font": "Arial", "from": "Georgia"}
    out = tmp_path / "o.pptx"
    apply_fixes(path, out, [fs[0].fix])
    e = next(e for e in load_deck(out).slides[2].elements if e.runs)
    assert [r.font for r in e.runs] == ["Arial", "Wingdings", "Arial"]


def test_f5_no_fix_for_grouped_element(tmp_path):
    prs = Presentation()
    for _ in range(2):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tf = s.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(1)).text_frame
        tf.text = LONG
        tf.paragraphs[0].runs[0].font.name = "Arial"
    s = prs.slides.add_slide(prs.slide_layouts[6])
    grp = s.shapes.add_group_shape()
    tb = grp.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    tb.text_frame.text = "Small note"
    tb.text_frame.paragraphs[0].runs[0].font.name = "Georgia"
    path = tmp_path / "g.pptx"; prs.save(path)
    fs = check_fonts(load_deck(path), None)
    assert fs and all(f.fix is None for f in fs)
