"""English sentences. The English builders live where they always have (copy.py, names.py,
spatial.py, layout_map.py and describe/__init__.py); this module gathers them under the API every
language provides."""
from __future__ import annotations

from slideproof.describe.copy import (COPY, FALLBACK, GROUPED, INTENT_GROUPED,  # noqa: F401
                                    intent_sentence)
from slideproof.describe.layout_map import slide_map  # noqa: F401
from slideproof.describe.names import element_label  # noqa: F401
from slideproof.describe.spatial import grid_location  # noqa: F401

CENTRED_SUFFIX = " and still centred"


def marked_sentence() -> str:
    return "You marked this as intentional."


def fix_label(f, label, el):
    from slideproof.describe import _fix_label
    return _fix_label(f, label, el)


def change_log(f, label, el):
    from slideproof.describe import _change_log
    return _change_log(f, label, el)


def slide_prefix(n: int, hidden: bool) -> str:
    return f"Slide {n} (hidden slide)" if hidden else f"Slide {n}"


def compare_alt(n: int, logs: list[str]) -> str:
    from slideproof.web.compare import alt_text
    return alt_text(n, logs)


_ROLLED = {"the problem was still there after the fix": "the problem was still there after the fix",
           "it caused a new problem": "it caused a new problem"}


def conf_word(conf: str) -> str:
    return conf


def rolled_reason(reason: str) -> str:
    return _ROLLED.get(reason, reason)
