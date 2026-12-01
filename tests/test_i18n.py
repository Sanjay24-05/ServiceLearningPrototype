"""Language choice, catalogues and parity between languages."""
import inspect
import re
from pathlib import Path

from slideproof.i18n import LANGS, catalogue, resolve_lang, t

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "slideproof" / "web" / "templates"


def test_resolve_lang():
    assert resolve_lang("kn", None) == "kn"
    assert resolve_lang("xx", "ta") == "ta"
    assert resolve_lang(None, "zz") == "en"
    assert resolve_lang(None, None) == "en"


def test_lang_names_are_in_their_own_script():
    assert LANGS == {"en": "English", "kn": "ಕನ್ನಡ", "ta": "தமிழ்", "ml": "മലയാളം"}


def test_every_template_key_exists_in_english():
    used = set()
    for p in TEMPLATES.glob("*.html"):
        used |= set(re.findall(r"""t\(lang,\s*["']([a-z_]+)["']""", p.read_text(encoding="utf-8")))
    assert used, "templates should use t(lang, ...)"
    assert used <= set(catalogue("en")), sorted(used - set(catalogue("en")))


def test_t_formats_and_calls():
    assert t("en", "report_h1", name="a.pptx") == "Report for a.pptx"
    assert t("en", "result_counts", applied=1, resolved=2, new=0) == (
        "1 fix applied. 2 problems resolved. 0 new problems among the problems this version checks.")


def test_choosing_a_language_sets_the_cookie_and_page_lang(client):
    r = client.get("/?lang=ta")
    assert r.status_code == 200
    assert '<html lang="ta">' in r.text
    assert r.cookies.get("lang") == "ta"
    assert '<html lang="ta">' in client.get("/about").text  # remembered


def test_unknown_lang_falls_back_and_is_not_reflected(client):
    r = client.get("/?lang=<script>x</script>")
    assert '<html lang="en">' in r.text
    assert "<script>x" not in r.text
    client.cookies.set("lang", "zz")
    assert '<html lang="en">' in client.get("/").text


def test_language_choice_on_start_page(client):
    html = client.get("/").text
    assert '<select name="lang" id="lang">' in html
    for code, name in LANGS.items():
        assert f'<option value="{code}" lang="{code}"' in html and name in html


def _placeholders(entry):
    if callable(entry):
        return tuple(inspect.signature(entry).parameters)
    return tuple(sorted(set(re.findall(r"{(\w+)}", entry))))


def ui_parity(code: str) -> list[str]:
    """Problems with a language's interface catalogue compared with English."""
    en, other = catalogue("en"), catalogue(code)
    problems = [f"missing {k}" for k in en if k not in other]
    problems += [f"extra {k}" for k in other if k not in en]
    problems += [f"placeholders {k}" for k in en
                 if k in other and _placeholders(en[k]) != _placeholders(other[k])]
    return problems


def test_english_parity_with_itself():
    assert ui_parity("en") == []


def test_progress_messages_are_stored_as_keys_and_read_in_any_language():
    from slideproof.i18n import fmt
    assert fmt("en", ("progress_checking_slide", {"i": 3, "n": 8})) == "Checking slide 3 of 8…"
    nested = ("progress_copy", {"inner": ("progress_rendering", {})})
    assert fmt("en", nested) == "Checking the corrected copy: Rendering slides…"


def test_status_of_unknown_run_uses_the_page_language(client):
    r = client.get("/runs/nope/status")
    assert r.status_code == 404
    assert r.json()["message"] == "This check has expired. Check the file again."


def test_error_page_and_deck_error_use_keys(client):
    r = client.post("/check", files={"file": ("a.txt", b"x")})
    assert "Save as .pptx and try again." in r.text
    from slideproof.loader import DeckError
    e = DeckError("x", "err_too_many_slides", limit=300)
    assert t("en", e.key, **e.kw) == "This presentation has more than 300 slides; the limit is 300."


def test_every_render_reason_has_a_key():
    from slideproof.i18n import REASON_KEYS
    for reason, key in REASON_KEYS.items():
        assert t("en", key) == reason


def test_english_language_module_has_the_full_api():
    from slideproof.describe.lang import missing_names, module
    assert missing_names("en") == []
    assert module("xx").__name__.endswith(".en")


def test_english_descriptions_unchanged_through_the_language_module(demo_deck):
    from slideproof.checks import run_checks
    from slideproof.describe import describe
    from slideproof.loader import load_deck
    deck = load_deck(demo_deck[0])
    for f in run_checks(deck, None):
        assert describe(f, deck) == describe(f, deck, lang="en")
        d = describe(f, deck)
        assert d.short.startswith(f"Slide {f.slide_index}")


# --- Kannada, Tamil and Malayalam ---------------------------------------------------------------
import pytest  # noqa: E402

REGIONAL = {"kn": (0x0C80, 0x0CFF), "ta": (0x0B80, 0x0BFF), "ml": (0x0D00, 0x0D7F)}
ALLOWED_ASCII = {"Slide", "Proof", "NVDA", "LibreOffice", "PowerPoint", "pptx", "SOFFICE_PATH", "eSpeak", "Ctrl"}


def _visible_text(html: str) -> str:
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    html = re.sub(r"<[^>]+>", " ", html)
    import html as h
    return h.unescape(html)


def _leftover_english(text: str) -> list[str]:
    text = re.sub(r'"[^"]*"', " ", text)          # deck text stays as it is, in quotes
    text = re.sub(r"\S+\.pptx", " ", text)        # file names
    text = text.replace("SOFFICE_PATH", " ")       # a setting name, typed as is
    words = re.findall(r"[A-Za-z]{3,}", text)
    return [w for w in words if w not in ALLOWED_ASCII]


def _script_share(text: str, block) -> float:
    letters = [c for c in text if c.isalpha()]
    ours = [c for c in letters if block[0] <= ord(c) <= block[1]]
    return len(ours) / max(1, len(letters))


@pytest.mark.parametrize("code", sorted(REGIONAL))
def test_regional_catalogue_and_module_parity(code):
    from slideproof.describe.lang import missing_names
    assert ui_parity(code) == []
    assert missing_names(code) == []
    assert t(code, "draft_notice")


@pytest.mark.parametrize("code", sorted(REGIONAL))
def test_regional_report_and_result_read_in_the_language(code, client, demo_deck):
    import time
    with open(demo_deck[0], "rb") as fh:
        r = client.post("/check", files={"file": ("demo_deck.pptx", fh.read())}, follow_redirects=False)
    run_id = r.headers["location"].split("/")[2]
    client.cookies.set("lang", code)
    for _ in range(300):
        if client.get(f"/runs/{run_id}/status").json()["state"] != "working":
            break
        time.sleep(0.1)
    pages = {"report": client.get(f"/runs/{run_id}/report").text}
    fixes = re.findall(r'value="(F\d:[^"]+)"', pages["report"])
    client.post(f"/runs/{run_id}/export", data={"fix": fixes})
    for _ in range(300):
        if client.get(f"/runs/{run_id}/status").json()["state"] != "working":
            break
        time.sleep(0.1)
    pages["result"] = client.get(f"/runs/{run_id}/result").text
    pages["about"] = client.get("/about").text
    pages["index"] = client.get("/").text
    for name, html in pages.items():
        assert f'<html lang="{code}">' in html, name
        assert t(code, "draft_notice") in _visible_text(html), name
        text = _visible_text(html)
        if name == "index":  # the language list names English, and setup problems may list paths
            text = text.replace("English", "")
        assert _leftover_english(text) == [], (name, _leftover_english(text)[:15])
        assert _script_share(text, REGIONAL[code]) >= 0.5, name


@pytest.mark.parametrize("code", sorted(REGIONAL))
def test_every_demo_finding_describes_in_the_language(code, demo_deck):
    from slideproof.checks import run_checks
    from slideproof.describe import describe
    from slideproof.describe.lang import module
    from slideproof.loader import load_deck
    from slideproof.prioritise import prioritise
    deck = load_deck(demo_deck[0])
    findings = run_checks(deck, None)
    grouped = prioritise(findings * 3, len(deck.slides)).visible  # exercises grouped wording
    for f in findings + grouped:
        d = describe(f, deck, lang=code)
        d2 = describe(f, deck, intentional=True, lang=code)
        d3 = describe(f, deck, marked=True, lang=code)
        for s in (d.headline, d.full, d.short, d.fix_label or "", d.change_log or "", d2.full, d3.full):
            assert _leftover_english(s) == [], s
    L = module(code)
    for s in deck.slides:
        for line in L.slide_map(s, deck):
            assert _leftover_english(line) == [], line
    assert _leftover_english(L.intent_sentence({"intent_p": 0.93, "intent_repeats": 5,
                                                "intent_reasons": ["repeats", "edges", "span",
                                                                   "no_text", "behind", "layout"]})) == []


# --- every kind of finding, fix and message, in every regional language ------------------------
def _synthetic(deck):
    """One finding per check variant and fix kind, built on the demo deck's elements."""
    from dataclasses import replace as _r
    from slideproof.findings import Finding, Fix
    s3 = deck.slides[2]
    pic = next(e for e in s3.elements if e.kind == "picture")
    txt = next(e for e in s3.elements if e.kind in ("body", "textbox") and (e.text or "").strip())
    fr = pic.frame.as_list()
    narrower = [fr[0], fr[1], fr[2] // 2, fr[3]]

    def F(check, ids, m, sev="visible", conf="definite", fix=None):
        return Finding(check, 3, s3.slide_id, ids, sev, conf, 0.5, m, fix)
    out = [
        F("C1", (pic.id,), {"edges": {"right": 0.2, "top": 0.1}}, fix=Fix("F1", "safe", pic.id, {"frame": fr, "scaled": True})),
        F("C1", (pic.id,), {"edges": {"left": 0.5}}, fix=Fix("F1", "safe", pic.id, {"frame": fr})),
        F("C2", (pic.id, txt.id), {"coverage": 0.95, "lower_is_text": True}, conf="likely",
          fix=Fix("F6", "confirm", pic.id, {"frame": fr, "scale": 0.8, "reshaped": True})),
        F("C2", (pic.id, txt.id), {"coverage": 0.1, "lower_is_text": False},
          fix=Fix("F6", "confirm", pic.id, {"frame": fr, "scale": 1.0})),
        F("C3", (txt.id,), {"edge": "bottom", "amount": 0.2}, conf="likely",
          fix=Fix("F7", "confirm", txt.id, {"sizes": [16.0] * len(txt.paragraphs)})),
        F("C3", (txt.id,), {"edge": "right", "amount": 1.5}, conf="likely"),
        F("C4", (pic.id,), {"ratio": 1.6, "direction": "wide"}, fix=Fix("F2", "safe", pic.id, {"frame": narrower})),
        F("C4", (pic.id,), {"ratio": 1.6, "direction": "tall"}, fix=Fix("F2", "safe", pic.id, {"frame": fr})),
        F("C5", (pic.id,), {"dpi": 50}),
        F("C6", (txt.id,), {"size": 10}), F("C6", (txt.id,), {"size": 14}, sev="minor"),
        F("C7", (txt.id,), {"ratio": 1.9, "need": 4.5}, conf="likely"),
        F("C8", (txt.id,), {"dx": 0, "dy": 700000, "others": 6}, fix=Fix("F3", "safe", txt.id, {"frame": fr})),
        F("C8", (txt.id,), {"dx": -50000, "dy": 0, "others": 1}),
        F("C9", (txt.id,), {"font": "Georgia", "main_font": "Arial"}, sev="minor",
          fix=Fix("F5", "confirm", txt.id, {"font": "Arial", "from": "Georgia"})),
        F("C9", (txt.id,), {"font": "Georgia", "main_font": "the theme font"}, sev="minor",
          fix=Fix("F5", "confirm", txt.id, {"font": None, "from": "Georgia"})),
        F("C11", (pic.id, txt.id), {"coverage": 0.97}, conf="likely"),
        F("C99", (txt.id,), {}),
    ]
    for kind in ("empty", "no_title", "offslide_title", "tiny", "off"):
        for sev in ("visible", "minor"):
            out.append(F("C10", (txt.id,), {"kind": kind}, sev=sev, fix=Fix("F4", "safe", txt.id, {})))
    grouped = [_r(f, measurements={"grouped": 7}, fix=None) for f in out[:17] + out[-1:]]
    intent = [_r(f, measurements={**f.measurements, "intent_p": 0.93, "intent_repeats": 5,
                                  "intent_reasons": ["repeats", "edges", "span", "no_text", "behind",
                                                     "layout"]}) for f in out[:3]]
    return out, grouped, intent


@pytest.mark.parametrize("code", sorted(REGIONAL))
def test_every_kind_of_finding_and_fix_reads_in_the_language(code, demo_deck):
    from slideproof.describe import describe
    from slideproof.describe.lang import module
    from slideproof.loader import load_deck
    deck = load_deck(demo_deck[0])
    out, grouped, intent = _synthetic(deck)
    assert len(grouped) > 10
    texts = []
    for f in out:
        d = describe(f, deck, lang=code)
        texts += [d.headline, d.full, d.short, d.fix_label or "", d.change_log or "",
                  describe(f, deck, marked=True, lang=code).full]
    for f in grouped:
        texts += [describe(f, deck, lang=code).full, describe(f, deck, intentional=True, lang=code).full]
    for f in intent:
        texts.append(describe(f, deck, intentional=True, lang=code).full)
    L = module(code)
    texts += [L.rolled_reason("the problem was still there after the fix"),
              L.rolled_reason("it caused a new problem"),
              L.compare_alt(3, [describe(out[0], deck, lang=code).change_log])]
    for s in texts:
        assert _leftover_english(s) == [], s
        assert "definite" not in s and "likely" not in s, s


@pytest.mark.parametrize("code", sorted(REGIONAL))
def test_progress_messages_read_in_the_language(code):
    from slideproof.i18n import fmt
    msg = fmt(code, ("progress_copy", {"inner": ("progress_checking_slide", {"i": 3, "n": 8})}))
    assert "3" in msg and "8" in msg and _leftover_english(msg) == []
