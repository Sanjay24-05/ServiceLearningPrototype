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
