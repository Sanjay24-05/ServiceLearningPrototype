"""The report as a plain-text file, in the chosen language."""
import re
import time

from slideproof.analysis import analyse
from slideproof.describe import describe
from slideproof.describe.text_report import text_report
from slideproof.i18n import t
from slideproof.prioritise import prioritise


def _analysis(monkeypatch, tmp_path, demo_deck):
    monkeypatch.setenv("SOFFICE_PATH", str(tmp_path / "missing.exe"))
    return analyse(demo_deck[0], tmp_path / "run")


def test_english_text_has_summary_tiers_and_every_finding(monkeypatch, tmp_path, demo_deck):
    a = _analysis(monkeypatch, tmp_path, demo_deck)
    text = text_report(a, "en", coverage="COVERAGE")
    assert text.splitlines()[0] == "Report for demo_deck.pptx"
    assert "8 slides checked." in text and "COVERAGE" in text
    assert "Visible problems (5)" in text and "Minor polish (2)" in text
    rep = prioritise(a.findings, len(a.deck.slides))
    for f in rep.visible + rep.minor:
        d = describe(f, a.deck)
        assert d.short in text and d.full in text
        if d.fix_label:
            assert d.fix_label in text


def test_changes_are_listed_when_given(monkeypatch, tmp_path, demo_deck):
    a = _analysis(monkeypatch, tmp_path, demo_deck)
    text = text_report(a, "en", coverage="", changes=["Slide 2: moved."])
    assert "Changes made" in text and "Slide 2: moved." in text


def test_kannada_text_is_in_kannada(monkeypatch, tmp_path, demo_deck):
    a = _analysis(monkeypatch, tmp_path, demo_deck)
    text = text_report(a, "kn", coverage="")
    assert t("kn", "visible_h", n=5) in text
    stripped = re.sub(r'"[^"]*"|\S+\.pptx|LibreOffice|Slide Proof', " ", text)
    assert re.findall(r"[A-Za-z]{3,}", stripped) == []


def test_download_is_utf8_with_bom_and_crlf(client, demo_deck):
    with open(demo_deck[0], "rb") as fh:
        r = client.post("/check", files={"file": ("demo_deck.pptx", fh.read())}, follow_redirects=False)
    run_id = r.headers["location"].split("/")[2]
    for _ in range(300):
        if client.get(f"/runs/{run_id}/status").json()["state"] != "working":
            break
        time.sleep(0.1)
    assert f'href="/runs/{run_id}/report.txt"' in client.get(f"/runs/{run_id}/report").text
    r = client.get(f"/runs/{run_id}/report.txt?lang=ta")
    assert r.status_code == 200
    assert r.content.startswith(b"\xef\xbb\xbf")
    body = r.content.decode("utf-8-sig")
    assert "\r\n" in body and "\n" not in body.replace("\r\n", "")
    from urllib.parse import unquote
    assert "demo_deck report (ta).txt" in unquote(r.headers["content-disposition"])
    assert t("ta", "report_h1", name="demo_deck.pptx") in body


def test_unknown_run_text_report_is_404(client):
    assert client.get("/runs/nope/report.txt").status_code == 404


def test_text_report_carries_the_notes_shown_on_the_page(monkeypatch, tmp_path, demo_deck):
    a = _analysis(monkeypatch, tmp_path, demo_deck)
    text = text_report(a, "en", coverage="", notes=["NOTE ONE", "NOTE TWO"],
                       rolled=["Couldn't safely fix: x. Reason: y."])
    assert "NOTE ONE" in text and "NOTE TWO" in text
    assert text.index("NOTE ONE") < text.index("Visible problems")
    assert "Couldn't safely fix: x. Reason: y." in text


def test_downloaded_text_includes_the_skipped_note(client, demo_deck):
    with open(demo_deck[0], "rb") as fh:
        r = client.post("/check", files={"file": ("demo_deck.pptx", fh.read())}, follow_redirects=False)
    run_id = r.headers["location"].split("/")[2]
    for _ in range(300):
        if client.get(f"/runs/{run_id}/status").json()["state"] != "working":
            break
        time.sleep(0.1)
    body = client.get(f"/runs/{run_id}/report.txt").content.decode("utf-8-sig")
    assert "checks were skipped because LibreOffice is not installed" in body
