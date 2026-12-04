"""Fixes for the 2026-12-03 WCAG audit (docs/testing/2026-12-03-wcag-audit.md)."""
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _report(client, demo_deck, lang=None):
    if lang:
        client.cookies.set("lang", lang)
    with open(demo_deck[0], "rb") as fh:
        r = client.post("/check", files={"file": ("demo_deck.pptx", fh.read())}, follow_redirects=False)
    run_id = r.headers["location"].split("/")[2]
    for _ in range(300):
        if client.get(f"/runs/{run_id}/status").json()["state"] != "working":
            break
        time.sleep(0.1)
    return run_id, client.get(f"/runs/{run_id}/report").text


def _ticks(html):
    """fix id -> ticked, for every fix checkbox on the page."""
    return {v: c == " checked" for v, c in
            re.findall(r'<input type="checkbox" name="fix" value="([^"]+)"[^>]*?( checked)?>', html)}


def _mark_target(html):
    return re.search(r'formaction="/runs/[^/]+/mark/([^"]+)"', html).group(1)


# 2. Marking keeps the user's fix choices -------------------------------------------------------
def test_marking_keeps_the_fix_choices_sent_with_it(client, demo_deck):
    run_id, rep = _report(client, demo_deck)
    ticks = _ticks(rep)
    on = [fid for fid, c in ticks.items() if c]
    assert len(on) >= 2
    keep = on[1:]                                   # the user unticks the first fix ...
    target = re.findall(r'formaction="/runs/[^/]+/mark/([^"]+)"', rep)[-1]  # ... marks another finding
    owner = rep.split(f'value="{on[0]}"')[0].rsplit('<h3 id="', 1)[-1].split('"')[0]
    assert owner != target
    client.post(f"/runs/{run_id}/mark/{target}", data={"fix": keep, "choices": "1"},
                follow_redirects=False)
    after = _ticks(client.get(f"/runs/{run_id}/report").text)
    assert after[on[0]] is False                   # stays unticked
    for fid in keep:
        if fid in after:
            assert after[fid] is True


def test_enter_in_a_checkbox_still_makes_the_copy(client, demo_deck):
    """The first submit button of the export form (the one Enter presses) has no formaction."""
    run_id, rep = _report(client, demo_deck)
    form = re.search(r'<form method="post" action="/runs/[^"]+/export">(.*?)</form>', rep, re.S).group(1)
    first = re.search(r"<button[^>]*>", form).group(0)
    assert "formaction" not in first
    assert 'formaction="/runs/' in form            # the mark buttons are in the form, sending the ticks
    assert '<input type="hidden" name="choices" value="1">' in form


# 1. Deck text keeps its own language on regional pages -----------------------------------------
def test_quoted_deck_text_is_tagged_english_on_a_kannada_page(client, demo_deck):
    run_id, rep = _report(client, demo_deck, "kn")
    assert '<span lang="en">&#34;Team photo&#34;</span>' in rep
    assert '<span lang="en">demo_deck.pptx</span>' in rep
    # a quoted Kannada term is not tagged English
    assert '<span lang="en">&#34;ಬಹುಶಃ' not in rep


def test_english_page_has_no_extra_language_spans(client, demo_deck):
    run_id, rep = _report(client, demo_deck, "en")
    assert '<span lang="en">' not in rep


# 3. Language menu is as tall as the buttons ----------------------------------------------------
def test_select_is_as_tall_as_buttons():
    css = (ROOT / "slideproof" / "web" / "static" / "style.css").read_text(encoding="utf-8")
    block = re.search(r"\nselect\s*\{([^}]*)\}", css)
    assert block and "min-height: 44px" in block.group(1) and "font: inherit" in block.group(1)


# 4 and 5. Upload errors show next to the field; error pages say what went wrong ----------------
def test_no_file_shows_the_error_on_the_start_page(client):
    r = client.post("/check", files={"file": ("", b"")})
    assert r.status_code == 400
    html = r.text
    assert 'id="file-error"' in html and "Choose a PowerPoint file (.pptx) first." in html
    assert re.search(r'<input id="file"[^>]*aria-invalid="true"', html)
    assert re.search(r'<form[^>]*method="post" action="/check"', html)


def test_file_input_is_only_invalid_after_a_failed_submit(client):
    # No `required`: NVDA then says "invalid entry" before the user has done anything
    # (docs/testing/2026-11-22-m1-audit.md, A1).
    html = client.get("/").text
    assert 'aria-invalid' not in html and " required" not in html.split("<form")[1]


def test_error_page_heading_says_what_went_wrong(client):
    r = client.get("/runs/nope/report")
    assert r.status_code == 404
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", r.text).group(1)
    assert h1 != "Slide Proof" and h1.strip()


# 6. After marking, a status line says where the finding went -----------------------------------
def test_marking_announces_the_move(client, demo_deck):
    run_id, rep = _report(client, demo_deck)
    target = _mark_target(rep)
    r = client.post(f"/runs/{run_id}/mark/{target}", data={"choices": "1"}, follow_redirects=False)
    loc = r.headers["location"]
    assert "moved=intentional" in loc and loc.endswith(f"#{target}")
    page = client.get(loc.split("#")[0]).text
    # NVDA does not announce a status line that is already there when the page loads (English
    # NVDA pass 2026-12-03), so the page starts with an empty status line and fills it in after
    # focusing the finding.
    assert '<p role="status" id="moved"></p>' in page
    assert 'data-moved="Moved to Probably intentional."' in page
    r = client.post(f"/runs/{run_id}/unmark/{target}", data={"choices": "1"}, follow_redirects=False)
    page = client.get(r.headers["location"].split("#")[0]).text
    assert 'data-moved="Moved back to the main list."' in page


# 7. Findings are not landmarks; layout summaries name their finding ----------------------------
def test_findings_are_not_landmarks_and_summaries_are_distinct(client, demo_deck):
    run_id, rep = _report(client, demo_deck)
    assert "<section aria-labelledby" not in rep
    names = re.findall(r'<summary>Layout of slide \d+<span class="visually-hidden">: (.*?)</span></summary>', rep)
    assert names and len(set(names)) == len(names)   # every summary names its own finding


# NVDA speaks aria-describedby text in its own interface language, not the page's (NVDA pass
# 2026-12-03, eSpeak NG on a Kannada page). So context goes inside the control's own name instead.
def test_no_descriptions_carry_translated_text(client, demo_deck):
    run_id, rep = _report(client, demo_deck, "kn")
    assert "aria-describedby" not in rep
    fid = re.search(r'formaction="/runs/[^/]+/mark/([^"]+)"', rep).group(1)
    button = re.search(rf'<button formaction="/runs/[^/]+/mark/{re.escape(fid)}"[^>]*>(.*?)</button>', rep, re.S).group(1)
    assert button.startswith("ಉದ್ದೇಶಪೂರ್ವಕ ಎಂದು ಗುರುತಿಸಿ<span class=\"visually-hidden\">")
    summary = re.search(r"<summary>(.*?)</summary>", rep, re.S).group(1)
    assert '<span class="visually-hidden">' in summary


def test_upload_error_is_part_of_the_field_label(client):
    client.cookies.set("lang", "kn")
    html = client.post("/check", files={"file": ("", b"")}).text
    assert "aria-describedby" not in html
    label = re.search(r'<label for="file">(.*?)</label>', html, re.S).group(1)
    assert "ಮೊದಲು ಒಂದು PowerPoint ಫೈಲ್ (.pptx) ಆಯ್ಕೆಮಾಡಿ." in label


def test_fix_labels_carry_the_page_language_on_regional_pages(client, demo_deck):
    """NVDA keeps a label's language when reading through the page only if the text sits in its own
    lang span (NVDA test 2026-12-03, variant 5). English pages need no span."""
    run_id, rep = _report(client, demo_deck, "kn")
    labels = re.findall(r'<label for="fix-[^"]+">(.*?)</label>', rep, re.S)
    assert labels and all(lab.startswith('<span lang="kn">') for lab in labels)
    client.cookies.set("lang", "en")
    rep_en = client.get(f"/runs/{run_id}/report").text
    assert all(not lab.startswith("<span") for lab in re.findall(r'<label for="fix-[^"]+">(.*?)</label>', rep_en, re.S))


def test_english_upload_error_is_said_once(client):
    """In English the alert announces the error; the label stays just the field's name."""
    client.cookies.set("lang", "en")
    html = client.post("/check", files={"file": ("", b"")}).text
    label = re.search(r'<label for="file">(.*?)</label>', html, re.S).group(1)
    assert label == "PowerPoint file (.pptx)"
    assert '<p id="file-error" role="alert">Choose a PowerPoint file (.pptx) first.</p>' in html
