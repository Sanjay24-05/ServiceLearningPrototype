"""Sentence builders per language. Each language module builds whole sentences from measurements,
because word order and noun endings differ between languages; nothing is translated word by word.
"""
from __future__ import annotations

from importlib import import_module

# Every language module must define these names.
API = ("COPY", "GROUPED", "FALLBACK", "INTENT_GROUPED", "intent_sentence", "marked_sentence",
       "fix_label", "change_log", "grid_location", "element_label", "slide_map", "slide_prefix",
       "compare_alt", "CENTRED_SUFFIX", "rolled_reason", "conf_word")


def module(code: str):
    """The language module for a code; English when there is none."""
    try:
        return import_module(f"slideproof.describe.lang.{code}")
    except ModuleNotFoundError:
        return import_module("slideproof.describe.lang.en")


def missing_names(code: str) -> list[str]:
    try:
        mod = import_module(f"slideproof.describe.lang.{code}")
    except ModuleNotFoundError:
        return list(API)
    missing = [n for n in API if not hasattr(mod, n)]
    en = import_module("slideproof.describe.lang.en")
    if hasattr(mod, "COPY"):
        missing += [f"COPY[{k}]" for k in en.COPY if k not in mod.COPY]
    if hasattr(mod, "GROUPED"):
        missing += [f"GROUPED[{k}]" for k in en.GROUPED if k not in mod.GROUPED]
    return missing
