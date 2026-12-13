from collections.abc import Iterator

from fastapi import APIRouter, Depends
from fastapi.responses import HTMLResponse, StreamingResponse
from sqlalchemy.orm import Session, defer

from app.db import SessionLocal
from app.deps import get_db, get_workspace
from app.models import RunResult, RunSummary, Workspace
from app.reports import iter_csv, iter_json, render_html
from app.routers.runs import _get_run

router = APIRouter(prefix="/api/workspaces/{workspace_id}/runs", tags=["exports"])


def _summaries(run_id: str, workspace_id: str, db: Session) -> list[RunSummary]:
    return (
        db.query(RunSummary)
        .filter_by(run_id=run_id, workspace_id=workspace_id)
        .order_by(RunSummary.metric_key)
        .all()
    )


def _results_query(run_id: str, workspace_id: str, db: Session):
    return (
        db.query(RunResult)
        .options(defer(RunResult.response_snapshot))
        .filter_by(run_id=run_id, workspace_id=workspace_id)
        .order_by(RunResult.row_index)
    )


def _stream_results(run_id: str, workspace_id: str) -> Iterator[RunResult]:
    # Its own session: the body streams after the request's session is done.
    with SessionLocal() as db:
        yield from _results_query(run_id, workspace_id, db).yield_per(200)


@router.get("/{run_id}/report.html")
def report_html(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
):
    run = _get_run(run_id, ws.id, db)
    results = _results_query(run.id, ws.id, db).all()
    return HTMLResponse(
        render_html(run, _summaries(run.id, ws.id, db), results),
        headers={"Content-Disposition": f'attachment; filename="run-{run.id}.html"'},
    )


@router.get("/{run_id}/results.csv")
def results_csv(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
):
    run = _get_run(run_id, ws.id, db)
    return StreamingResponse(
        iter_csv(run, _stream_results(run.id, ws.id)),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="run-{run.id}.csv"'},
    )


@router.get("/{run_id}/results.json")
def results_json(
    run_id: str,
    ws: Workspace = Depends(get_workspace),
    db: Session = Depends(get_db),
):
    run = _get_run(run_id, ws.id, db)
    return StreamingResponse(
        iter_json(run, _summaries(run.id, ws.id, db), _stream_results(run.id, ws.id)),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="run-{run.id}.json"'},
    )
