"""Scoring-correctness regressions: each test drives the real normaliser,
worker or upstream metric class for one review finding."""
import asyncio
import json

import httpx
import pytest


def _worker_run(db, monkeypatch, *, schema_map, rows, metrics, kind, **run_fields):
    from app import storage
    from app.models import Dataset, Run, User, Workspace

    user = User(email=f"{kind}-{len(rows)}@example.com", password_hash="x")
    db.add(user)
    db.flush()
    workspace = Workspace(name="Scoring", owner_id=user.id)
    db.add(workspace)
    db.flush()
    dataset = Dataset(
        workspace_id=workspace.id,
        name="Rows",
        format="json",
        row_count=len(rows),
        storage_path=f"datasets/{workspace.id}/rows.json",
        schema_map=schema_map,
    )
    db.add(dataset)
    db.flush()
    run = Run(
        workspace_id=workspace.id,
        dataset_id=dataset.id,
        name="Scoring",
        mode=run_fields.pop("mode", "static"),
        metric_config={"metrics": metrics},
        judge_config={},
        definition_snapshot={"schema_map": schema_map, "sample": {"kind": kind}},
        progress_total=len(rows),
        **run_fields,
    )
    db.add(run)
    db.commit()
    monkeypatch.setattr(storage, "get_object", lambda key: json.dumps(rows).encode())
    return run


def _capture_adapter(monkeypatch, kind):
    from app import tasks
    from app.evals.base import CallableAdapter, MetricScore

    seen = []

    def scorer(sample, judge, config):
        seen.append(sample)
        return MetricScore("test.capture", 1.0, "ok", True)

    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.capture": CallableAdapter(
                key="test.capture",
                framework="test",
                display_name="Capture",
                description="",
                requires=frozenset(),
                scorer=scorer,
                sample_kind=kind,
                resource_fn=lambda config: frozenset(),
            )
        },
    )
    return seen


def _fake_gateway(monkeypatch, handler):
    """Route the OpenAI-compatible client to a handler instead of the network."""
    from app import connections

    monkeypatch.setattr(
        connections,
        "safe_transport",
        lambda url, async_=False: httpx.MockTransport(handler),
    )


def _completion(content: str) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "id": "c",
            "object": "chat.completion",
            "created": 0,
            "model": "judge",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        },
    )


# H5: the endpoint answer is the evaluated reply of a conversation.
def test_endpoint_conversation_scores_the_live_answer(db, monkeypatch):
    from app import tasks
    from app.models import RunResult

    run = _worker_run(
        db,
        monkeypatch,
        schema_map={"turns": "history"},
        rows=[
            {
                "history": [
                    {"role": "user", "content": "q"},
                    {"role": "assistant", "content": "old"},
                ]
            },
            {"history": [{"role": "user", "content": "q"}]},
        ],
        metrics=[{"key": "test.capture"}],
        kind="conversation",
        mode="endpoint",
        endpoint_config={
            "url": "https://example.com/chat",
            "method": "POST",
            "headers": {},
            "body_template": {"history": "{{turns}}"},
            "response_mappings": {"actual_output": "$.answer"},
        },
    )
    monkeypatch.setattr(
        tasks,
        "call_endpoint",
        lambda config, row, *, encrypted_headers: ("new", {"answer": "new"}, 5.0),
    )
    seen = _capture_adapter(monkeypatch, "conversation")

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    assert [[turn.content for turn in sample.turns] for sample in seen] == [
        ["q", "new"],
        ["q", "new"],
    ]
    results = db.query(RunResult).order_by(RunResult.row_index).all()
    assert [result.actual for result in results] == ["new", "new"]


# H5: preflight agrees with the worker; source turns come from the dataset.
def test_endpoint_conversation_run_needs_dataset_turns(
    client, auth_headers, db, monkeypatch
):
    from tests.test_runs import _ready_dataset

    workspace, dataset, connection = _ready_dataset(
        db, schema_map={"input": "prompt"}
    )
    response = client.post(
        f"/api/workspaces/{workspace.id}/runs",
        json={
            "dataset_id": dataset.id,
            "name": "Live chat",
            "mode": "endpoint",
            "metrics": [{"key": "deepeval.conversation_completeness"}],
            "judge": {"connection_id": connection.id, "model": "gpt-4.1-mini"},
            "endpoint_config": {
                "url": "https://example.com/chat",
                "body_template": {"q": "{{input}}"},
                "response_mappings": {"actual_output": "$.a", "turns": "$.turns"},
            },
        },
        headers=auth_headers,
    )
    assert response.status_code == 422
    assert "turns column" in response.json()["detail"]


# H8: a record without tool lists cannot "match" another empty list.
def test_missing_evidence_fails_instead_of_scoring():
    from app.evals.normalizers import normalize_sample
    from app.evals.registry import METRICS

    mapping = {
        "input": "q",
        "actual_output": "a",
        "agent_trace": "trace",
        "tools_called": "called",
        "expected_tools": "expected",
    }
    trace = {"q": "x", "a": "y", "trace": [{"type": "step"}]}
    missing = normalize_sample("agent_trace", trace, mapping)
    with pytest.raises(ValueError, match="needs expected_tools"):
        METRICS["deepeval.tool_correctness"].score(missing, None, {})
    explicit = normalize_sample(
        "agent_trace", {**trace, "called": "[]", "expected": "[]"}, mapping
    )
    assert METRICS["deepeval.tool_correctness"].score(explicit, None, {}).score == 1.0

    blank = normalize_sample(
        "single_turn",
        {"q": "x", "a": "y", "docs": ""},
        {"input": "q", "actual_output": "a", "retrieval_contexts": "docs"},
    )
    assert blank.retrieval_contexts is None
    with pytest.raises(ValueError, match="needs retrieval_contexts"):
        METRICS["ragas.context_relevance"].score(blank, None, {})


# H9: explicit empty arguments are exact; a bare name is a wildcard.
def test_tool_call_f1_keeps_explicit_empty_arguments():
    from app.evals.normalizers import normalize_sample
    from app.evals.registry import METRICS

    mapping = {
        "input": "q",
        "actual_output": "a",
        "agent_trace": "trace",
        "tools_called": "called",
        "expected_tools": "expected",
    }
    base = {
        "q": "x",
        "a": "y",
        "trace": [{"type": "step"}],
        "called": [{"name": "ping", "arguments": {"mode": "test"}}],
    }
    metric = METRICS["ragas.tool_call_f1"]
    exact = normalize_sample(
        "agent_trace", {**base, "expected": [{"name": "ping", "arguments": {}}]}, mapping
    )
    assert metric.score(exact, None, {}).score == 0.0
    shorthand = normalize_sample("agent_trace", {**base, "expected": ["ping"]}, mapping)
    assert metric.score(shorthand, None, {}).score == 1.0


# H10: structured answers stay JSON.
def test_structured_values_are_normalised_as_json():
    from app.evals.normalizers import normalize_sample

    sample = normalize_sample(
        "single_turn",
        {"q": {"ask": "status"}, "a": {"ok": True}, "e": ["é", None]},
        {"input": "q", "actual_output": "a", "expected_output": "e"},
    )
    assert sample.input == '{"ask": "status"}'
    assert sample.actual_output == '{"ok": true}'
    assert sample.expected_output == '["é", null]'


# H11 / L3: a legacy `contexts` mapping reaches the scorer through the worker.
def test_worker_scores_legacy_contexts_mapping(db, monkeypatch):
    from app import tasks
    from app.models import RunResult

    run = _worker_run(
        db,
        monkeypatch,
        schema_map={"input": "prompt", "actual_output": "answer", "contexts": "docs"},
        rows=[{"prompt": "p", "answer": "a", "docs": ["citation"]}],
        metrics=[{"key": "test.capture"}],
        kind="single_turn",
    )
    seen = _capture_adapter(monkeypatch, "single_turn")

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    assert seen[0].retrieval_contexts == ["citation"]
    assert db.query(RunResult).one().contexts == ["citation"]


# H12: keyless custom connections work on the async (Ragas) client.
def test_keyless_async_client_drops_authorization(monkeypatch):
    from openai import AsyncOpenAI

    from app.connections import openai_client_args

    seen = []

    def handler(request):
        seen.append(request.headers.get("authorization"))
        return httpx.Response(200, json={"object": "list", "data": []})

    _fake_gateway(monkeypatch, handler)
    client = AsyncOpenAI(
        **openai_client_args(
            "openai_compatible", "http://gateway.test/v1", None, async_=True
        )
    )

    async def list_models():
        return await client.models.list()

    asyncio.run(list_models())
    assert seen == [None]


# H16: judge calls are never replayed, and a half-judged row fails.
def test_context_relevance_needs_both_ratings_without_replays(monkeypatch):
    from app.evals import judges, ragas
    from app.evals.base import EvalRow, JudgeConfig

    statuses = iter([500, 200, 200, 200, 200, 200])
    calls = []

    def handler(request):
        calls.append(request.url.path)
        if next(statuses) == 500:
            return httpx.Response(500, json={"error": {"message": "boom"}})
        return _completion('{"rating": 2}')

    _fake_gateway(monkeypatch, handler)
    judge = JudgeConfig(
        "openai_compatible", "judge", "key", base_url="http://gateway.test/v1"
    )
    row = EvalRow(
        input="When was Einstein born?",
        actual_output="1879",
        retrieval_contexts=["Einstein was born in 1879 in Ulm."],
    )
    with pytest.raises(ValueError, match="both ratings"):
        ragas.score_metric("context_relevance", row, judge, {})
    assert len(calls) == 2  # one failed rating, one good one; nothing replayed

    assert judges._client(judge).max_retries == 0
    assert judges._client(JudgeConfig("anthropic", "m", "k")).max_retries == 0


# M11: summaries record the threshold strict mode really applied.
def test_summary_records_strict_mode_threshold(db, monkeypatch):
    from app import tasks
    from app.evals.deepeval import _make_metric
    from app.models import RunSummary

    config = {"key": "deepeval.tool_correctness", "threshold": 0.6, "strict_mode": True}
    run = _worker_run(
        db,
        monkeypatch,
        schema_map={
            "input": "q",
            "actual_output": "a",
            "agent_trace": "trace",
            "tools_called": "called",
            "expected_tools": "expected",
        },
        rows=[
            {
                "q": "x",
                "a": "y",
                "trace": [{"type": "tool", "name": "search"}],
                "called": [{"name": "search"}],
                "expected": ["search", "lookup"],
            }
        ],
        metrics=[config],
        kind="agent_trace",
    )

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    upstream = _make_metric("tool_correctness", None, config).threshold
    assert db.query(RunSummary).one().threshold == upstream == 1.0


# M16: an embedding-only selection needs no chat judge.
def test_embedding_only_run_launches_without_judge(
    client, auth_headers, db, monkeypatch
):
    from app import tasks
    from app.models import Run
    from tests.test_runs import _ready_dataset

    workspace, dataset, connection = _ready_dataset(
        db,
        schema_map={"input": "q", "actual_output": "a", "expected_output": "e"},
    )
    monkeypatch.setattr(tasks, "dispatch_outbox_event", lambda event_id: True)
    body = {
        "dataset_id": dataset.id,
        "name": "Similarity",
        "mode": "static",
        "metrics": [{"key": "ragas.semantic_similarity"}],
    }
    missing = client.post(
        f"/api/workspaces/{workspace.id}/runs", json=body, headers=auth_headers
    )
    assert missing.status_code == 422
    response = client.post(
        f"/api/workspaces/{workspace.id}/runs",
        json={
            **body,
            "judge": {
                "embedding_connection_id": connection.id,
                "embedding_model": "text-embedding-3-small",
            },
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    run = db.get(Run, response.json()["id"])
    assert "connection_id" not in run.judge_config
    judge = tasks._resolve_run_judge(db, run)
    assert (judge.provider, judge.model) == (None, None)
    assert judge.embedding_provider == "openai"
    assert judge.embedding_api_key == "sk-test"


# M19: unsupported schema shapes are a 422, underscore keys are supported.
def test_json_schema_type_lists_and_underscore_keys(
    client, auth_headers, db, monkeypatch
):
    from app.evals.json_schema import model_from_object_schema
    from tests.test_runs import _ready_dataset

    workspace, dataset, connection = _ready_dataset(db)
    response = client.post(
        f"/api/workspaces/{workspace.id}/runs",
        json={
            "dataset_id": dataset.id,
            "name": "Nullable",
            "mode": "static",
            "metrics": [
                {
                    "key": "deepeval.json_correctness",
                    "config": {
                        "expected_schema": {
                            "type": "object",
                            "properties": {"n": {"type": ["integer", "null"]}},
                        }
                    },
                }
            ],
            "judge": {"connection_id": connection.id, "model": "gpt-4.1-mini"},
        },
        headers=auth_headers,
    )
    assert response.status_code == 422
    assert "single type name" in str(response.json()["detail"])

    model = model_from_object_schema(
        {
            "type": "object",
            "properties": {"_id": {"type": "string"}},
            "required": ["_id"],
        }
    )
    model.model_validate_json('{"_id": "a"}')
    with pytest.raises(ValueError):
        model.model_validate_json("{}")


# M29 (Ragas part): the judge token limit reaches Ragas.
def test_ragas_judge_uses_configured_max_tokens(monkeypatch):
    from app.config import settings
    from app.evals.base import JudgeConfig
    from app.evals.judges import ragas_llm

    monkeypatch.setattr(settings, "judge_max_tokens", 777)
    llm = ragas_llm(JudgeConfig("openai", "judge", "key"))
    assert llm.model_args["max_tokens"] == 777
