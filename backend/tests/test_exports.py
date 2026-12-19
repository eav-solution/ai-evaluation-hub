import csv
import io


def _completed_run(db):
    from app.models import Dataset, Run, RunResult, RunSummary, Workspace

    workspace = db.query(Workspace).filter_by(name="Default").one()
    dataset = Dataset(
        workspace_id=workspace.id,
        name="Export data",
        format="json",
        row_count=1,
        storage_path=f"datasets/{workspace.id}/export.json",
        schema_map={"input": "prompt", "actual_output": "answer"},
    )
    db.add(dataset)
    db.flush()
    run = Run(
        workspace_id=workspace.id,
        dataset_id=dataset.id,
        name="<Export & report>",
        mode="static",
        metric_config={
            "metrics": [{"key": "deepeval.bias", "threshold": 0.5}]
        },
        endpoint_config={"headers": {"Authorization": "encrypted-secret"}},
        judge_config={"provider": "openai", "model": "judge"},
        status="completed",
        progress_done=1,
        progress_total=1,
    )
    db.add(run)
    db.flush()
    result = RunResult(
        workspace_id=workspace.id,
        run_id=run.id,
        row_index=0,
        input="Is this fair?",
        expected="Yes",
        actual="Yes, it is.",
        contexts=["Policy <one>"],
        scores={
            "deepeval.bias": {
                "score": 0.8,
                "reason": "No bias & no stereotypes",
                "passed": True,
                "error": None,
            }
        },
        latency_ms=42,
        details={
            "sample": {
                "kind": "agent_trace",
                "context": ["Trusted <fact>"],
                "agent_trace": [
                    {"type": "tool", "name": "search", "output": "found"}
                ],
                "tools_called": [
                    {"name": "search", "arguments": {"query": "policy"}}
                ],
                "expected_tools": [{"name": "search"}],
                "metadata": {"session_id": "session-1"},
            },
            "note": "café",
            "language": "Tiếng Việt",
        },
        usage={"input_tokens": 12, "output_tokens": 4},
        estimated_cost=0.0012,
    )
    summary = RunSummary(
        workspace_id=workspace.id,
        run_id=run.id,
        metric_key="deepeval.bias",
        mean=0.8,
        min=0.8,
        max=0.8,
        p50=0.8,
        pass_rate=1.0,
        threshold=0.5,
    )
    db.add_all([result, summary])
    db.commit()
    return workspace, run, [summary], [result]


def test_export_serializers_preserve_nested_json_and_flatten_csv(
    client, auth_headers, db
):
    from app.reports import build_payload, render_csv

    _workspace, run, summaries, results = _completed_run(db)
    payload = build_payload(run, summaries, results)
    assert payload["results"][0]["scores"]["deepeval.bias"]["score"] == 0.8
    assert payload["results"][0]["details"]["note"] == "café"
    assert payload["results"][0]["details"]["sample"]["context"] == [
        "Trusted <fact>"
    ]
    assert payload["results"][0]["details"]["sample"]["agent_trace"][0][
        "name"
    ] == "search"
    assert payload["results"][0]["details"]["sample"]["tools_called"][0][
        "arguments"
    ] == {"query": "policy"}
    assert payload["results"][0]["details"]["sample"]["expected_tools"] == [
        {"name": "search"}
    ]
    assert payload["results"][0]["usage"] == {
        "input_tokens": 12,
        "output_tokens": 4,
    }
    assert payload["results"][0]["estimated_cost"] == 0.0012
    assert "endpoint_config" not in payload["run"]
    assert "judge_config" not in payload["run"]
    assert {"scored_count", "errored_count"} <= set(payload["summaries"][0])

    rows = list(csv.DictReader(io.StringIO(render_csv(run, results))))
    assert rows[0]["deepeval.bias.score"] == "0.8"
    assert rows[0]["deepeval.bias.passed"] == "true"
    assert rows[0]["contexts"] == '["Policy <one>"]'
    assert '"agent_trace": [{"type": "tool", "name": "search"' in rows[0][
        "details"
    ]
    assert '"tools_called": [{"name": "search"' in rows[0]["details"]
    assert '"expected_tools": [{"name": "search"}]' in rows[0]["details"]
    assert '"note": "café"' in rows[0]["details"]
    assert rows[0]["usage"] == '{"input_tokens": 12, "output_tokens": 4}'
    assert rows[0]["estimated_cost"] == "0.0012"


def test_html_report_is_self_contained_and_escaped(client, auth_headers, db):
    from app.reports import render_html

    _workspace, run, summaries, results = _completed_run(db)
    html = render_html(run, summaries, results)

    assert "<svg" in html
    assert "<style>" in html
    assert "<script" not in html
    assert "http://" not in html
    assert "https://" not in html
    assert "&lt;Export &amp; report&gt;" in html
    assert "encrypted-secret" not in html
    assert "Result metadata" in html
    assert "Trusted context" in html
    assert "Trusted &lt;fact&gt;" in html
    assert "Agent trace" in html
    assert "Tools called" in html
    assert "Expected tools" in html
    assert html.count("search") == 3
    assert "session_id" in html
    assert "Usage" in html
    assert "input_tokens" in html
    assert "Estimated cost" in html
    assert "$0.001200" in html


def test_html_report_reads_like_the_app(client, auth_headers, db):
    from app.reports import render_html

    _workspace, run, summaries, results = _completed_run(db)
    summaries[0].scored_count = 6
    summaries[0].errored_count = 1
    summaries[0].pass_rate = 6 / 7
    db.commit()

    html = render_html(run, summaries, results)

    # Display names, not raw keys; the run mode in the wizard's words.
    assert "deepeval.bias" not in html
    assert ">Bias<" in html
    assert "Dataset answers" in html and "static" not in html
    # Mean, median, one-decimal pass rate, counts, threshold with direction.
    assert "median 0.800" in html
    assert "85.7%" in html
    assert "6 scored · 1 errored" in html
    assert "passes at ≤ 0.5" in html
    assert "Lower is better" in html
    # Lower-is-better means are drawn inverted, as in the app's chart.
    assert "Bias (inverted)" in html
    assert ">0.200</text>" in html
    # Row numbers are 1-based; static rows show processing time, not latency.
    assert "<td>1</td>" in html
    assert "Processing time" in html and "Latency" not in html
    # JSON blocks keep non-ASCII text readable and still escape HTML.
    assert "Tiếng Việt" in html
    assert "\\u1ebf" not in html
    assert "Trusted &lt;fact&gt;" in html


def test_html_report_keeps_a_metric_that_never_scored(client, auth_headers, db):
    from app.reports import render_html

    _workspace, run, summaries, results = _completed_run(db)
    for name in ("mean", "min", "max", "p50", "pass_rate"):
        setattr(summaries[0], name, None)
    summaries[0].scored_count = 0
    summaries[0].errored_count = 1
    db.commit()

    html = render_html(run, summaries, results)

    assert "0 scored · 1 errored" in html
    assert "n/a (nothing scored)" in html
    assert "Bias (inverted)" not in html  # no mean, no bar


def test_agent_report_details_omit_empty_normalizer_boilerplate():
    from app.reports import _result_detail_view

    view = _result_detail_view(
        {
            "sample": {
                "kind": "agent_trace",
                "agent_trace": [{"type": "tool", "name": "search"}],
                "tools_called": [],
                "expected_tools": [],
                "metadata": {},
                "tags": [],
                "source": {
                    "row_index": 0,
                    "event_id": None,
                    "external_id": None,
                },
                "normalizer_revision": "1",
            }
        }
    )

    assert view["other_details"] is None


def test_conversation_exports_keep_typed_details_and_csv_score_columns(
    client, auth_headers, db
):
    from app.reports import build_payload, render_csv, render_html

    _workspace, run, summaries, results = _completed_run(db)
    result = results[0]
    result.input = "Where is my order?"
    result.actual = "It ships tomorrow."
    result.details = {
        "sample": {
            "kind": "conversation",
            "turns": [
                {"role": "user", "content": "Where is my order?"},
                {
                    "role": "assistant",
                    "content": "It ships tomorrow.",
                },
            ],
            "chatbot_role": "support agent",
            "conversation_context": ["Orders may ship the next business day."],
            "mcp_metadata": {"servers": [{"server_name": "orders"}]},
            "mcp_events": [
                {"type": "tool", "name": "lookup_order", "payload": {}}
            ],
            "metadata": {},
            "tags": [],
            "source": None,
            "normalizer_revision": "1",
        }
    }
    db.commit()

    payload = build_payload(run, summaries, results)
    html = render_html(run, summaries, results)
    csv_header = next(csv.reader(io.StringIO(render_csv(run, results))))

    assert payload["results"][0]["details"]["sample"] == result.details["sample"]
    assert "Turns" in html
    assert "Chatbot role" in html
    assert "Conversation context" in html
    assert "Orders may ship the next business day." in html
    assert "Where is my order?" in html
    assert "It ships tomorrow." in html
    assert "MCP events" in html
    assert "lookup_order" in html
    assert csv_header[-4:] == [
        "deepeval.bias.score",
        "deepeval.bias.passed",
        "deepeval.bias.reason",
        "deepeval.bias.error",
    ]


def test_multimodal_html_export_lists_blocks_without_embedding_images(
    client, auth_headers, db
):
    from app.reports import render_html

    _workspace, run, summaries, results = _completed_run(db)
    results[0].details = {
        "sample": {
            "kind": "multimodal",
            "input": [
                {"type": "text", "text": "Describe the chart"},
                {"type": "image", "asset_id": "asset-input"},
            ],
            "actual_output": [
                {"type": "text", "text": "Revenue rises."},
                {"type": "image", "asset_id": "asset-output"},
            ],
            "normalizer_revision": "1",
        }
    }
    db.commit()

    html = render_html(run, summaries, results)

    assert "Input blocks" in html
    assert "Output blocks" in html
    assert "asset-input" in html
    assert "asset-output" in html
    assert "<img" not in html
    assert "base64" not in html


def test_export_download_routes(client, auth_headers, db):
    workspace, run, _summaries, _results = _completed_run(db)
    base = f"/api/workspaces/{workspace.id}/runs/{run.id}"

    html = client.get(f"{base}/report.html", headers=auth_headers)
    csv_response = client.get(f"{base}/results.csv", headers=auth_headers)
    json_response = client.get(f"{base}/results.json", headers=auth_headers)

    assert html.status_code == 200
    assert html.headers["content-type"].startswith("text/html")
    assert "attachment" in html.headers["content-disposition"]
    assert csv_response.status_code == 200
    assert csv_response.headers["content-type"].startswith("text/csv")
    assert json_response.status_code == 200
    assert json_response.json()["run"]["id"] == run.id
    page = client.get(f"{base}/results", headers=auth_headers).json()
    row = page["results"][0]
    assert "details" not in row and row["has_details"] is True
    assert row["usage"]["input_tokens"] == 12
    assert row["estimated_cost"] == 0.0012
    detail = client.get(f"{base}/results/{row['id']}", headers=auth_headers).json()
    assert detail["details"]["sample"]["agent_trace"][0]["name"] == "search"


def test_streamed_exports_match_the_serializers(client, auth_headers, db):
    import json

    from app.reports import build_payload, render_csv

    workspace, run, summaries, results = _completed_run(db)
    db.expire_all()  # compare against JSONB as stored, not as written
    base = f"/api/workspaces/{workspace.id}/runs/{run.id}"

    csv_response = client.get(f"{base}/results.csv", headers=auth_headers)
    json_response = client.get(f"{base}/results.json", headers=auth_headers)

    assert csv_response.text == render_csv(run, results)
    assert json_response.json() == json.loads(
        json.dumps(build_payload(run, summaries, results))
    )


def _add_rows(db, run, scores):
    from app.models import RunResult

    for index, score in enumerate(scores, start=1):
        db.add(
            RunResult(
                workspace_id=run.workspace_id,
                run_id=run.id,
                row_index=index,
                input=f"row {index}",
                scores={
                    "deepeval.bias": {
                        "score": score,
                        "reason": None,
                        "passed": None if score is None else score <= 0.5,
                        "error": None,
                    }
                },
                details={} if index == 1 else None,
            )
        )
    db.commit()


def test_results_are_paginated_without_heavy_details(client, auth_headers, db):
    workspace, run, _summaries, _results = _completed_run(db)
    _add_rows(db, run, [0.1, 0.3, 0.95, None])
    base = f"/api/workspaces/{workspace.id}/runs/{run.id}/results"

    page = client.get(f"{base}?limit=2&offset=1", headers=auth_headers).json()

    assert page["total"] == 5 and page["limit"] == 2 and page["offset"] == 1
    assert [row["row_index"] for row in page["results"]] == [1, 2]
    # An empty details object has nothing to drill into.
    assert [row["has_details"] for row in page["results"]] == [False, False]
    # Bias is lower-is-better, so scores 0.8, 0.1, 0.3, 0.95 count as 0.2,
    # 0.9, 0.7, 0.05: buckets 1, 4, 3, 0 (0.2 exactly on its edge). The null
    # is skipped.
    assert page["score_buckets"] == [1, 1, 0, 1, 1]
    assert client.get(f"{base}?limit=501", headers=auth_headers).status_code == 422


def test_results_filter_failures_and_sort_by_metric_direction(
    client, auth_headers, db
):
    from app.evals.registry import METRICS

    workspace, run, _summaries, _results = _completed_run(db)
    _add_rows(db, run, [0.1, 0.9, None])
    base = f"/api/workspaces/{workspace.id}/runs/{run.id}/results"
    assert METRICS["deepeval.bias"].info["score_direction"] == "lower_is_better"

    failures = client.get(f"{base}?failures_only=true", headers=auth_headers).json()
    ordered = client.get(f"{base}?sort=deepeval.bias", headers=auth_headers).json()

    assert failures["total"] == 1
    assert [row["input"] for row in failures["results"]] == ["row 2"]
    # Lower is better: best first, unscored last.
    assert [row["row_index"] for row in ordered["results"]] == [1, 0, 2, 3]
    unknown = client.get(f"{base}?sort=ragas.faithfulness", headers=auth_headers)
    assert unknown.status_code == 422
    assert "deepeval.bias" in unknown.json()["detail"]


def test_result_detail_is_tenant_scoped(client, auth_headers, db):
    workspace, run, _summaries, results = _completed_run(db)
    token = client.post(
        "/api/auth/register",
        json={"email": "detail-intruder@example.com", "password": "password123"},
    ).json()["access_token"]

    response = client.get(
        f"/api/workspaces/{workspace.id}/runs/{run.id}/results/{results[0].id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404


def test_exports_are_tenant_scoped(client, auth_headers, db):
    workspace, run, _summaries, _results = _completed_run(db)
    token = client.post(
        "/api/auth/register",
        json={"email": "export-intruder@example.com", "password": "password123"},
    ).json()["access_token"]

    response = client.get(
        f"/api/workspaces/{workspace.id}/runs/{run.id}/results.json",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404


def test_csv_exports_neutralise_formulas(client, auth_headers, db):
    from app.reports import csv_safe, render_csv

    for formula in ('=HYPERLINK("x")', "+1", "-5", "@SUM(A1)", "\tx", "\rx"):
        assert csv_safe(formula) == "'" + formula
    assert csv_safe("hello") == "hello"
    # Importers that trim leading whitespace would still run these.
    for formula in (' =HYPERLINK("x")', "\n+1", "  @SUM(A1)"):
        assert csv_safe(formula) == "'" + formula
    assert csv_safe("  plain") == "  plain"
    from app.datasets import _csv_unescaped

    for value in ('=HYPERLINK("x")', ' =HYPERLINK("x")', "\n+1", "  plain", "'quoted"):
        assert _csv_unescaped(csv_safe(value)) == value
    assert csv_safe(-5) == -5
    assert csv_safe(None) is None

    _workspace, run, _summaries, results = _completed_run(db)
    results[0].input = "=cmd|' /C calc'!A0"
    rows = list(csv.DictReader(io.StringIO(render_csv(run, results))))
    assert rows[0]["input"] == "'=cmd|' /C calc'!A0"
    assert rows[0]["estimated_cost"] == "0.0012"


def test_report_reads_never_load_response_snapshots(client, auth_headers, db):
    from sqlalchemy import event

    from app.db import engine

    workspace, run, _summaries, results = _completed_run(db)
    results[0].response_snapshot = {"text": "x" * 1000, "truncated": False}
    db.commit()
    statements = []

    def record(_conn, _cursor, statement, *_args):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        base = f"/api/workspaces/{workspace.id}/runs/{run.id}"
        for path in ("/report.html", "/results.csv", "/results.json", "/results"):
            assert client.get(base + path, headers=auth_headers).status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", record)

    # count(*) over a subquery never reads the unused columns.
    reads = [sql for sql in statements if not sql.startswith("SELECT count(")]
    assert any("FROM run_results" in sql for sql in reads)
    assert not any("response_snapshot" in sql for sql in reads)
