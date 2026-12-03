"""FastAPI app: upload, progress, report, export, result, download."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Form, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.trustedhost import TrustedHostMiddleware

from slideproof import intent
from slideproof.analysis import analyse
from slideproof.prioritise import prioritise
from slideproof.demo_deck import build_demo_deck
from slideproof.describe import describe
from slideproof.describe.lang import module as lang_module
from slideproof.describe.text_report import text_report
from slideproof.describe.layout_map import slide_map
from slideproof.describe.coverage import (cannot_check_sentence, checked_sentence,
                                          checks_run_items, not_checked_sentence, plural,
                                          unchecked_sentence)
from slideproof.fixes import FIX_ORDER
from slideproof.i18n import COOKIE, LANGS, REASON_KEYS, deck_html, resolve_lang, t, t_html
from slideproof.verify import export_and_verify
from slideproof.web import compare
from slideproof.web.runs import Run, RunStore, startup_check

HERE = Path(__file__).parent
MAX_BYTES = 50 * 1024 * 1024
EXPIRED = "err_expired"


def create_app(runs_root: Path, extra_hosts: tuple[str, ...] = ()) -> FastAPI:
    app = FastAPI()
    intent.available()  # load the model now, so the first check is not slower
    app.add_middleware(TrustedHostMiddleware,
                       allowed_hosts=["127.0.0.1", "localhost", *extra_hosts])
    store = RunStore(Path(runs_root))
    templates = Jinja2Templates(directory=str(HERE / "templates"))
    templates.env.filters["plural"] = plural
    templates.env.globals["t"] = t_html
    templates.env.globals["langs"] = LANGS
    templates.env.globals["deck"] = deck_html
    app.mount("/static", StaticFiles(directory=str(HERE / "static")),
              name="static")

    def lang_of(request: Request) -> str:
        return resolve_lang(request.query_params.get("lang"), request.cookies.get(COOKIE))

    def page(request: Request, name: str, status: int = 200, **ctx):
        lang = lang_of(request)
        resp = templates.TemplateResponse(request, name, {"lang": lang, **ctx},
                                          status_code=status)
        if request.query_params.get("lang") in LANGS:
            resp.set_cookie(COOKIE, lang, max_age=365 * 24 * 3600, path="/", samesite="lax")
        return resp

    def error(request: Request, key: str, status: int = 400, **kw):
        return page(request, "error.html", status, message=t(lang_of(request), key, **kw))

    def skipped_note(an, lang: str) -> str | None:
        if an.skipped_note is None:
            return None
        reason = an.render.reason or ""
        key = REASON_KEYS.get(reason)
        return t(lang, "skipped_note", reason=t(lang, key) if key else reason)

    def coverage_text(lang: str) -> str:
        coverage = checked_sentence(lang)
        if intent.available():
            coverage += " " + t(lang, "intent_coverage")
        return coverage

    def find(run_id: str) -> Run | None:
        try:
            return store.get(run_id)
        except KeyError:
            return None

    def items(run: Run, findings, intentional: bool = False, lang: str = "en") -> list[dict]:
        deck = run.analysis.deck
        out = []
        for f in findings:
            user = f.id in run.marked
            d = describe(f, deck, intentional, user, lang)
            st = deck.slides[f.slide_index - 1].title_text
            title = (t(lang, "finding_title_named", n=f.slide_index, title=st, headline=d.headline)
                     if st else t(lang, "finding_title", n=f.slide_index, headline=d.headline))
            out.append({"f": f, "d": d, "title": title,
                        "layout": lang_module(lang).slide_map(deck.slides[f.slide_index - 1], deck),
                        "preticked": not intentional,
                        "checked": (f.fix is not None and (
                            f.fix.fix_id in run.choices if run.choices is not None
                            else not intentional and f.fix.safety == "safe")),
                        "marked": user,
                        "markable": not intentional and "grouped" not in f.measurements})
        return out

    def change_lines(run: Run, ex, lang: str = "en") -> list[tuple[int, str]]:
        """(slide number, change-log line) of the applied fixes, in FIX_ORDER."""
        suffix = lang_module(lang).CENTRED_SUFFIX
        findings = {f.fix.fix_id: f for f in run.analysis.findings if f.fix}
        reshaped = {fx.element_id for fx in ex.applied if fx.kind == "F6"}
        out = []
        for fx in sorted(ex.applied, key=lambda x: FIX_ORDER.index(x.kind)):
            f = findings[fx.fix_id]
            line = describe(f, run.analysis.deck, lang=lang).change_log
            if line and fx.kind == "F2" and fx.element_id in reshaped and suffix:
                line = line.replace(suffix, "")  # the move changes where it sits
            if line:
                out.append((f.slide_index, line))
        return out

    def change_logs(run: Run, ex, lang: str = "en") -> dict[int, list[str]]:
        """Change-log lines of the applied fixes, by slide number."""
        logs: dict[int, list[str]] = {}
        for n, line in change_lines(run, ex, lang):
            logs.setdefault(n, []).append(line)
        return logs

    def _start_analysis(run: Run, path: Path):
        def job(progress):
            run.analysis = analyse(path, run.dir, progress)
            return f"/runs/{run.id}/report"

        store.start(run, job)
        return RedirectResponse(f"/runs/{run.id}/progress", status_code=303)

    @app.get("/")
    def index(request: Request):
        return page(request, "index.html", problems=startup_check(lang_of(request)))

    @app.get("/about")
    def about(request: Request):
        lang = lang_of(request)
        return page(request, "about.html", checks=checks_run_items(lang),
                    not_checked=not_checked_sentence(lang),
                    accuracy=intent.accuracy(),
                    cannot_check=cannot_check_sentence(lang))

    def upload_error(request: Request, key: str):
        lang = lang_of(request)
        return page(request, "index.html", 400, problems=startup_check(lang),
                    file_error=t(lang, key))

    @app.post("/check")
    async def check(request: Request):
        # An empty file field arrives as a plain string, not an upload, so
        # validate by hand instead of letting FastAPI answer with a 422.
        file = (await request.form()).get("file")
        if not hasattr(file, "read") or not (file.filename or "").strip():
            return upload_error(request, "err_choose_file")
        name = Path((file.filename or "").replace("\\", "/")).name
        if not name.lower().endswith(".pptx"):
            return upload_error(request, "err_save_pptx")
        size, chunks = 0, []
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_BYTES:
                return upload_error(request, "err_too_large")
            chunks.append(chunk)
        run = store.create(name)
        path = run.dir / "original" / name
        try:
            path.write_bytes(b"".join(chunks))
        except OSError:
            return upload_error(request, "err_bad_name")

        return _start_analysis(run, path)

    @app.post("/demo")
    def demo(request: Request):
        run = store.create("demo_deck.pptx")
        folder = run.dir / "original"
        try:
            path, _ = build_demo_deck(folder)
        except Exception:
            return error(request, "err_demo")
        return _start_analysis(run, path)

    @app.get("/runs/{run_id}/progress")
    def progress_page(request: Request, run_id: str):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        return page(request, "progress.html", run=run,
                    snap=store.snapshot(run, lang_of(request)))

    @app.get("/runs/{run_id}/status")
    def status(request: Request, run_id: str):
        run = find(run_id)
        lang = lang_of(request)
        if run is None:
            return JSONResponse({"state": "error", "message": t(lang, EXPIRED),
                                 "next": None}, status_code=404)
        return store.snapshot(run, lang)

    @app.get("/runs/{run_id}/report")
    def report(request: Request, run_id: str):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        if run.analysis is None:
            return RedirectResponse(f"/runs/{run_id}/progress",
                                    status_code=303)
        an = run.analysis
        rep = prioritise(an.findings, len(an.deck.slides), intent.threshold(),
                         frozenset(tuple(run.marked)))
        lang = lang_of(request)
        coverage = coverage_text(lang)
        moved = request.query_params.get("moved")
        moved = t(lang, f"moved_{moved}") if moved in ("intentional", "main") else None
        return page(request, "report.html", run=run, rep=rep, moved=moved,
                    note=skipped_note(run.analysis, lang),
                    intent_note=t(lang, "intent_unavailable") if run.analysis.intent_note else None,
                    coverage=coverage,
                    unchecked=unchecked_sentence(run.analysis.deck, lang),
                    visible=items(run, rep.visible, lang=lang),
                    minor=items(run, rep.minor, lang=lang),
                    intentional=items(run, rep.intentional, True, lang))

    @app.get("/runs/{run_id}/report.txt")
    def report_text(request: Request, run_id: str):
        run = find(run_id)
        if run is None or run.analysis is None:
            return error(request, EXPIRED, 404)
        lang = lang_of(request)
        an, ex = run.analysis, run.export
        changes = [line for _, line in change_lines(run, ex, lang)] if ex is not None else None
        rolled = None
        if ex is not None:
            findings = {f.fix.fix_id: f for f in an.findings if f.fix}
            L = lang_module(lang)
            rolled = [t(lang, "rolled_item",
                        headline=describe(findings[fx.fix_id], an.deck, lang=lang).headline,
                        reason=L.rolled_reason(why)) for fx, why in ex.rolled_back]
        notes = [unchecked_sentence(an.deck, lang), skipped_note(an, lang),
                 t(lang, "intent_unavailable") if an.intent_note else None]
        body = text_report(an, lang, frozenset(tuple(run.marked)), coverage_text(lang), changes,
                           notes, rolled)
        name = f"{Path(run.filename).stem} report ({lang}).txt"
        return Response(body.replace("\n", "\r\n").encode("utf-8-sig"),
                        media_type="text/plain; charset=utf-8",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})

    async def _mark(run_id: str, finding_id: str, request: Request, on: bool):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        if run.analysis is None:
            return RedirectResponse(f"/runs/{run_id}/progress", status_code=303)
        if store.snapshot(run)["state"] == "working":
            return RedirectResponse(f"/runs/{run.id}/progress", status_code=303)
        if finding_id not in {f.id for f in run.analysis.findings}:
            return error(request, "err_not_in_report", 404)
        form = await request.form()
        if form.get("choices"):  # the report's ticks came with the button: keep them
            run.choices = set(form.getlist("fix"))
        moved = "intentional" if on else "main"
        if on:
            an = run.analysis
            rep = prioritise(an.findings, len(an.deck.slides), intent.threshold(),
                             frozenset(tuple(run.marked)))
            ok = {f.id for f in rep.visible + rep.minor if "grouped" not in f.measurements}
            if finding_id not in ok:
                return RedirectResponse(f"/runs/{run.id}/report#{finding_id}", status_code=303)
            run.marked.add(finding_id)
        else:
            run.marked.discard(finding_id)
        run.export, run.compare = None, []  # an earlier result no longer matches the report
        return RedirectResponse(f"/runs/{run.id}/report?moved={moved}#{finding_id}", status_code=303)

    @app.post("/runs/{run_id}/mark/{finding_id}")
    async def mark(request: Request, run_id: str, finding_id: str):
        return await _mark(run_id, finding_id, request, True)

    @app.post("/runs/{run_id}/unmark/{finding_id}")
    async def unmark(request: Request, run_id: str, finding_id: str):
        return await _mark(run_id, finding_id, request, False)

    @app.post("/runs/{run_id}/export")
    async def export(request: Request, run_id: str,
                     fix: list[str] = Form(default=[])):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        if run.analysis is None:
            return error(request, "err_not_finished")
        if store.snapshot(run)["state"] == "working":
            return RedirectResponse(f"/runs/{run.id}/progress",
                                    status_code=303)
        original = run.analysis
        marked = [f for f in original.findings if f.id in run.marked]
        blocked = {f.fix.fix_id for f in marked if f.fix}
        blocked |= {f"F6:{e}" for f in marked if f.check_id == "C4" for e in f.element_ids}
        by_id = {f.fix.fix_id: f.fix for f in original.findings
                 if f.fix and f.fix.fix_id not in blocked}
        selected = [by_id[i] for i in dict.fromkeys(fix) if i in by_id]
        if not selected:
            return page(request, "result.html", run=run, none_selected=True)
        out = run.dir / "output" / f"{Path(run.filename).stem} (checked).pptx"

        lang = lang_of(request)

        def job(progress):
            run.compare = []
            compare.clear(run.dir)
            ex = export_and_verify(original, selected, out, run.dir, progress)
            progress("progress_images")
            run.compare = compare.build(run.dir, original, ex, change_logs(run, ex, lang),
                                        lang_module(lang).compare_alt)
            run.export = ex
            return f"/runs/{run.id}/result"

        store.start(run, job, "progress_applying", clear_export=True)
        return RedirectResponse(f"/runs/{run.id}/progress", status_code=303)

    @app.get("/runs/{run_id}/result")
    def result(request: Request, run_id: str):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        ex = run.export
        if ex is None:
            return RedirectResponse(f"/runs/{run_id}/progress",
                                    status_code=303)
        findings = {f.fix.fix_id: f for f in run.analysis.findings if f.fix}
        deck = run.analysis.deck
        lang = lang_of(request)
        L = lang_module(lang)
        rolled = [(describe(findings[fx.fix_id], deck, lang=lang).headline, L.rolled_reason(why))
                  for fx, why in ex.rolled_back]
        changes = [line for _, line in change_lines(run, ex, lang)]
        return page(request, "result.html", run=run, ex=ex, rolled=rolled,
                    changes=changes,
                    compare=[(f"/runs/{run.id}/compare/{n}.png", alt)
                             for n, alt in run.compare],
                    stem=Path(run.filename).stem, none_selected=False)

    @app.get("/runs/{run_id}/compare/{n}.png")
    def compare_image(request: Request, run_id: str, n: str):
        run = find(run_id)
        num = compare.parse_n(n)
        if run is None or run.export is None or num is None:
            return error(request, "err_no_image", 404)
        if num not in {m for m, _ in run.compare}:
            return error(request, "err_no_image", 404)
        path = compare.image_path(run.dir, num)
        if not path.is_file():
            return error(request, "err_no_image", 404)
        # A later export of this run rewrites the image at the same URL.
        return FileResponse(path, media_type="image/png",
                            headers={"Cache-Control": "no-store"})

    @app.get("/runs/{run_id}/download")
    def download(request: Request, run_id: str):
        run = find(run_id)
        if run is None:
            return error(request, EXPIRED, 404)
        if run.export is None or run.export.output is None:
            return error(request, "err_no_copy", 404)
        return FileResponse(
            run.export.output,
            media_type="application/vnd.openxmlformats-officedocument."
                       "presentationml.presentation",
            filename=f"{Path(run.filename).stem} (checked).pptx")

    return app
