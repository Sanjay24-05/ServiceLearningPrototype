"""Analysis pipeline: load, render, check, prioritise."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from slideproof import intent
from slideproof.checks import run_checks
from slideproof.findings import Finding
from slideproof.loader import load_deck
from slideproof.model import DeckModel
from slideproof.prioritise import Report, prioritise
from slideproof.render import RenderResult, render_deck
from slideproof.render.link import link_spans


@dataclass
class Analysis:
    deck: DeckModel
    render: RenderResult
    findings: list[Finding]
    report: Report
    skipped_note: str | None
    intent_note: str | None = None


def analyse(pptx: Path, run_dir: Path,
            progress: Callable[..., None] = lambda key, **kw: None) -> Analysis:
    progress("progress_reading")
    deck = load_deck(pptx)
    progress("progress_rendering")
    render = render_deck(pptx, run_dir, [s.hidden for s in deck.slides])
    if render.status == "ok":
        render.linked = link_spans(deck, render)
    n = len(deck.slides)
    for i in range(1, n + 1):
        progress("progress_checking_slide", i=i, n=n)
    findings = run_checks(deck, render)
    findings, intent_note = intent.judge(findings, deck)
    report = prioritise(findings, n, intent.threshold())
    note = None
    if render.status != "ok":
        note = ("Note: text overflow, contrast and text size checks were skipped because "
                f"{render.reason}.")
    return Analysis(deck, render, findings, report, note, intent_note)
