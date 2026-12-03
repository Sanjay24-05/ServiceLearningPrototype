"""Languages Slide Proof can speak, and the catalogue of fixed interface text.

A catalogue entry is either a format string or a function taking keyword arguments, for sentences
whose shape depends on numbers (plurals, optional parts). Each language owns its whole sentences.
"""
from __future__ import annotations

import re
from importlib import import_module

LANGS = {"en": "English", "kn": "ಕನ್ನಡ", "ta": "தமிழ்", "ml": "മലയാളം"}
DEFAULT = "en"
COOKIE = "lang"

_CATALOGUES: dict[str, dict] = {}


def catalogue(lang: str) -> dict:
    """The interface catalogue for a language; English when that language has none yet."""
    if lang not in _CATALOGUES:
        try:
            _CATALOGUES[lang] = import_module(f"slideproof.i18n.ui_{lang}").UI
        except ModuleNotFoundError:
            _CATALOGUES[lang] = import_module("slideproof.i18n.ui_en").UI
    return _CATALOGUES[lang]


def resolve_lang(query: str | None, cookie: str | None) -> str:
    """?lang= wins when it is a known code, then the cookie, then English."""
    for code in (query, cookie):
        if code in LANGS:
            return code
    return DEFAULT


def t(lang: str, key: str, **kw) -> str:
    entry = catalogue(lang if lang in LANGS else DEFAULT)[key]
    return entry(**kw) if callable(entry) else entry.format(**kw)


def t_html(lang: str, key: str, **kw):
    """t() for templates: the catalogue text is trusted, every argument is escaped."""
    from markupsafe import Markup, escape
    safe = {k: escape(v) if isinstance(v, str) else v for k, v in kw.items()}
    out = t(lang, key, **safe)
    return [Markup(x) for x in out] if isinstance(out, list) else Markup(out)


# English render-failure reasons (RenderResult.reason) and their catalogue keys.
REASON_KEYS = {"LibreOffice is not installed": "reason_no_lo",
               "LibreOffice took too long": "reason_timeout",
               "LibreOffice could not render this file": "reason_cannot_render",
               "page count did not match slide count": "reason_page_count"}


def fmt(lang: str, msg) -> str:
    """A stored message, (key, kwargs), in a language. Argument values may themselves be
    stored messages, so "Checking the corrected copy: Rendering slides…" translates whole."""
    if isinstance(msg, str):
        return msg
    key, kw = msg
    return t(lang, key, **{k: fmt(lang, v) if isinstance(v, tuple) else v for k, v in kw.items()})


_QUOTED = re.compile(r"&#34;(.*?)&#34;")
_FILE = re.compile(r"(?<![\w&#;])([\w.\- ()]*?\.pptx)\b")
_LATIN = re.compile(r"[A-Za-z]")
_INDIC = re.compile(r"[\u0B80-\u0D7F]")


def deck_html(lang: str, text) -> "Markup":
    """Escaped text for a page; on a non-English page, quoted deck text and file names written in
    Latin script are wrapped in <span lang="en"> so a screen reader reads them with an English voice
    (WCAG 3.1.2). The deck's own language is unknown, so Latin script is taken to be English."""
    from markupsafe import Markup, escape
    html = str(escape(text))
    if lang == DEFAULT:
        return Markup(html)

    def latin(s: str) -> bool:
        return bool(_LATIN.search(s)) and not _INDIC.search(s)

    html = _QUOTED.sub(lambda m: f'<span lang="en">&#34;{m.group(1)}&#34;</span>'
                       if latin(m.group(1)) else m.group(0), html)
    return Markup(_FILE.sub(lambda m: f'<span lang="en">{m.group(1)}</span>'
                            if latin(m.group(1)) else m.group(0), html))
