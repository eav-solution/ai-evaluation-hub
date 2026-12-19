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
            {"history": [
                {"role": "user", "content": "q"},
                {"role": "assistant", "content": "checking", "tools_called": [{"name": "lookup"}]},
                {"role": "tool", "content": "42"},
            ]},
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
        ["q", "checking", "42", "new"],
    ]
    assert seen[-1].turns[1].tools_called[0].name == "lookup"
    results = db.query(RunResult).order_by(RunResult.row_index).all()
    assert [result.actual for result in results] == ["new"] * 3


# C3: the endpoint is not sent the dataset reply its answer replaces.
def test_endpoint_request_omits_the_reply_being_replaced(db, monkeypatch):
    from app import tasks

    history = [
        {"role": "user", "content": "hi"},
        {"role": "assistant", "content": "hello"},
        {"role": "user", "content": "q"},
        {"role": "assistant", "content": "old"},
    ]
    run = _worker_run(
        db,
        monkeypatch,
        schema_map={"turns": "history"},
        rows=[{"history": history}],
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
    sent = []

    def call_endpoint(config, row, *, encrypted_headers):
        sent.append([turn.content for turn in row.turns])
        return "new", {"answer": "new"}, 5.0

    monkeypatch.setattr(tasks, "call_endpoint", call_endpoint)
    seen = _capture_adapter(monkeypatch, "conversation")

    tasks.evaluate_run.run(run.id)

    assert sent == [["hi", "hello", "q"]]
    assert [turn.content for turn in seen[0].turns] == ["hi", "hello", "q", "new"]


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


# C2: every metric that reads per-turn retrieval or tools scores live turns.
@pytest.mark.parametrize("metric", [
    "turn_faithfulness", "turn_contextual_relevancy",
    "turn_contextual_precision", "turn_contextual_recall",
    "goal_accuracy", "conversation_tool_correctness",
    "mcp_task_completion", "multi_turn_mcp_use",
])
def test_live_per_turn_metrics_require_response_turns(client, auth_headers, db, monkeypatch, metric):
    from app import tasks
    from tests.test_runs import _ready_dataset

    workspace, dataset, connection = _ready_dataset(
        db, schema_map={
            "turns": "history", "expected_outcome": "reference",
            "expected_tools": "tools", "mcp_metadata": "mcp",
        }
    )
    catalog = {item["key"]: item for item in client.get("/api/metrics", headers=auth_headers).json()}
    assert catalog[f"deepeval.{metric}"]["needs_returned_turns"] is True
    assert catalog["deepeval.knowledge_retention"]["needs_returned_turns"] is False
    monkeypatch.setattr(tasks, "dispatch_outbox_event", lambda event_id: True)
    url = f"/api/workspaces/{workspace.id}/runs"
    mappings = {"actual_output": "$.answer"}
    body = {
        "dataset_id": dataset.id,
        "name": "Live turn RAG",
        "mode": "endpoint",
        "metrics": [{"key": f"deepeval.{metric}"}],
        "judge": {"connection_id": connection.id, "model": "gpt-4.1-mini"},
        "endpoint_config": {"url": "https://example.com/chat", "response_mappings": mappings},
    }
    refused = client.post(url, json=body, headers=auth_headers)
    assert refused.status_code == 422
    assert "turns" in refused.json()["detail"]
    mappings["turns"] = "$.turns"
    assert client.post(url, json=body, headers=auth_headers).status_code == 201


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


def test_argument_checks_distinguish_empty_arguments_from_wildcards():
    from app.evals.registry import METRICS
    from app.evals.samples import AgentTraceSample

    first = {"name": "ping", "arguments": {"id": 1}}
    empty = {"name": "ping", "arguments": {}}

    def sample(called, expected):
        return AgentTraceSample(
            input="q", actual_output="a", agent_trace=[{"type": "tool"}],
            tools_called=called, expected_tools=expected,
        )

    correctness = METRICS["deepeval.tool_correctness"]
    config = correctness.validate_config({"evaluation_params": ["input_parameters"]})
    assert correctness.score(sample([first], [empty]), None, config).score == 0
    assert correctness.score(sample([empty], [empty]), None, config).score == 1
    assert correctness.score(sample([first], ["ping"]), None, config).score == 1


def test_tool_f1_reserves_exact_calls_before_matching_wildcards():
    from app.evals.registry import METRICS
    from app.evals.samples import AgentTraceSample

    metric = METRICS["ragas.tool_call_f1"]
    first = {"name": "ping", "arguments": {"id": 1}}
    second = {"name": "ping", "arguments": {"id": 2}}
    empty = {"name": "ping", "arguments": {}}

    def score(called, expected):
        sample = AgentTraceSample(
            input="q", actual_output="a", agent_trace=[{"type": "tool"}],
            tools_called=called, expected_tools=expected,
        )
        return metric.score(sample, None, {}).score

    for called in ([first, second], [second, first]):
        assert score(called, [first, "ping"]) == 1
        assert score(called, ["ping", first]) == 1
    assert score([first], [first, "ping"]) == 0.6667
    assert score([empty], ["ping", empty]) == 0.6667
    assert score([first, second], ["ping"]) == 0.6667


# C5/H7: repeated calls and repeated wildcards count as multisets.
def test_tool_f1_matches_repeated_calls_as_multisets():
    import itertools
    import random

    from app.evals.registry import METRICS
    from app.evals.samples import AgentTraceSample

    metric = METRICS["ragas.tool_call_f1"]

    def score(called, expected):
        sample = AgentTraceSample(
            input="q", actual_output="a", agent_trace=[{"type": "tool"}],
            tools_called=called, expected_tools=expected,
        )
        return metric.score(sample, None, {}).score

    def oracle(called, expected):
        # Every way to give each expected call a distinct called one (or none).
        best = 0
        options = [None, *range(len(called))]
        for picks in itertools.product(options, repeat=len(expected)):
            used = [p for p in picks if p is not None]
            if len(used) != len(set(used)):
                continue
            if all(
                p is None
                or (called[p]["name"] == e["name"] and e["arguments"] in (None, called[p]["arguments"]))
                for e, p in zip(expected, picks)
            ):
                best = max(best, len(used))
        return round(2 * best / (len(called) + len(expected)), 4)

    a, b, wild = ({"name": "ping", "arguments": {"id": 1}},
                  {"name": "ping", "arguments": {"id": 2}},
                  {"name": "ping", "arguments": None})
    assert score([a, b], [wild, wild]) == 1.0
    assert score([a], [wild, wild]) == 0.6667
    assert score([a, a], [a]) == 0.6667
    assert score([a, a], [a, a]) == 1.0

    rng = random.Random(7)
    calls = [a, b, {"name": "ping", "arguments": {}}, {"name": "pong", "arguments": {"id": 1}}]
    for _ in range(300):
        called = rng.choices(calls, k=rng.randint(0, 4))
        expected = rng.choices([*calls, wild, {"name": "pong", "arguments": None}], k=rng.randint(1, 4))
        assert score(called, expected) == oracle(called, expected), (called, expected)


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
    with pytest.raises(ValueError, match="both ratings; the judge call failed: .*boom"):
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
@pytest.mark.parametrize("with_exact", [False, True])
def test_embedding_only_run_launches_without_judge(
    client, auth_headers, db, monkeypatch, with_exact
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
    if with_exact:
        body["metrics"].append({"key": "deepeval.exact_match"})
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
    if with_exact:
        from app.evals.samples import SingleTurnSample

        row = SingleTurnSample(input="q", actual_output="a", expected_output="a")
        metric = tasks.METRICS["deepeval.exact_match"]
        assert metric.score(row, judge, metric.default_config()).score == 1


# H4: the worker scores judge-free metrics beside an embedding-only judge.
def test_worker_scores_exact_match_with_embedding_only_judge(db, monkeypatch):
    from app import tasks
    from app.evals.deepeval import DETERMINISTIC_METRICS
    from app.evals.registry import METRICS
    from app.models import ProviderConnection, RunResult

    assert {f"deepeval.{name}" for name in DETERMINISTIC_METRICS} == {
        key
        for key, adapter in METRICS.items()
        if adapter.framework == "deepeval" and not adapter.resources()
    }
    run = _worker_run(
        db,
        monkeypatch,
        schema_map={"input": "q", "actual_output": "a", "expected_output": "e"},
        rows=[{"q": "q", "a": "Paris", "e": "Paris"}],
        metrics=[{"key": "deepeval.exact_match"}, {"key": "ragas.semantic_similarity"}],
        kind="single_turn",
    )
    connection = ProviderConnection(
        workspace_id=run.workspace_id,
        name="Gateway",
        connection_type="openai_compatible",
        base_url="http://gateway.test/v1",
    )
    db.add(connection)
    db.flush()
    run.judge_config = {"embedding_connection_id": connection.id, "embedding_model": "emb"}
    db.commit()

    def embeddings(request):
        texts = json.loads(request.content)["input"]
        texts = [texts] if isinstance(texts, str) else texts
        return httpx.Response(200, json={
            "object": "list",
            "model": "emb",
            "data": [
                {"object": "embedding", "index": i, "embedding": [1.0, 0.0]}
                for i in range(len(texts))
            ],
            "usage": {"prompt_tokens": 1, "total_tokens": 1},
        })

    _fake_gateway(monkeypatch, embeddings)
    tasks.evaluate_run.run(run.id)
    db.expire_all()

    result = db.query(RunResult).one()
    assert result.error is None
    assert {key: value["score"] for key, value in result.scores.items()} == {
        "deepeval.exact_match": 1.0,
        "ragas.semantic_similarity": 1.0,
    }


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


# --- Review 2026-12-19 ------------------------------------------------------


def test_inverted_metric_passes_a_score_exactly_at_its_threshold():
    from app.evals.base import JudgeConfig
    from app.evals.deepeval import _make_metric

    metric = _make_metric(
        "hallucination", JudgeConfig("openai", "judge", "key"), {"threshold": 0.7}
    )
    # 7 of 10 contexts contradicted: upstream scores 3 / 10, the hub shows 0.7.
    assert 1 - 3 / 10 == 0.7
    assert 3 / 10 >= metric.threshold == 0.3


def test_threshold_description_follows_the_score_direction():
    from app.evals.registry import METRICS

    def description(key):
        return METRICS[key].config_schema()["properties"]["threshold"]["description"]

    for key in ("deepeval.toxicity", "deepeval.hallucination", "ragas.noise_sensitivity"):
        assert "at or below" in description(key), key
    assert "at or above" in description("deepeval.faithfulness")


def _loop_trace(*events):
    from app.evals.samples import AgentTraceSample

    return AgentTraceSample(input="q", actual_output="done", agent_trace=list(events))


def test_loop_detection_sample_scores_and_default_threshold():
    from app.evals.normalizers import normalize_sample
    from app.evals.registry import METRICS
    from tests.test_remaining_metrics import _rows

    adapter = METRICS["deepeval.agent_loop_detection"]
    config = adapter.default_config()
    mapping = {field: field for field in ("input", "actual_output", "agent_trace")}
    results = [
        adapter.score(normalize_sample("agent_trace", row, mapping), None, config)
        for row in _rows("agentic/trace/deepeval_agent_loop_detection.json")
    ]
    assert [(r.score, r.passed) for r in results] == [
        (1.0, True), (0.35, False), (0.6, False)
    ]
    # Three identical calls: the mildest repetition, 0.40 x 0.5 lost.
    mild = adapter.score(
        _loop_trace(*[{"type": "tool", "name": "search", "input": {"q": "a"}}] * 3),
        None,
        config,
    )
    assert (mild.score, mild.passed) == (0.8, False)


def test_loop_detection_reads_common_event_type_spellings():
    from app.evals.deepeval import score_metric

    calls = [{"type": "Tool_Call", "name": "search", "input": {"q": "a"}}] * 6
    assert score_metric("agent_loop_detection", _loop_trace(*calls), None, {}).score == 0.6


def test_empty_answers_are_scored_not_errors():
    from app.evals.deepeval import score_metric
    from app.evals.samples import AgentTraceSample, SingleTurnSample

    miss = score_metric(
        "exact_match",
        SingleTurnSample(input="", actual_output="", expected_output="a"),
        None,
        {"threshold": 1.0},
    )
    assert (miss.score, miss.passed) == (0.0, False)
    with pytest.raises(ValueError, match="needs an expected output"):
        score_metric(
            "exact_match",
            SingleTurnSample(input="q", actual_output="", expected_output="  "),
            None,
            {},
        )
    trace = AgentTraceSample(
        input="q", actual_output="", agent_trace=[{"type": "tool", "name": "a"}],
        tools_called=[],
    )
    assert score_metric("agent_loop_detection", trace, None, {}).score == 1.0
    allowed = score_metric(
        "tool_permission", trace, None, {"allowed_tools": ["a"], "threshold": 1.0}
    )
    assert (allowed.score, allowed.passed) == (1.0, True)


def test_conversation_tool_correctness_counts_calls_before_the_first_user_turn():
    from app.evals.deepeval import score_metric
    from app.evals.samples import ConversationSample

    sample = ConversationSample.model_validate({
        "turns": [
            {"role": "assistant", "content": "Hi!", "tools_called": [{"name": "lookup"}]},
            {"role": "user", "content": "Status?"},
            {"role": "assistant", "content": "Shipped."},
        ],
        "expected_tools": ["lookup"],
    })
    assert score_metric("conversation_tool_correctness", sample, None, {}).score == 1.0


def test_hallucination_accepts_retrieval_contexts_alone():
    from app.evals.registry import METRICS

    adapter = METRICS["deepeval.hallucination"]
    assert adapter.missing_requirements({}, {"input", "actual_output", "retrieval_contexts"}) == frozenset()
    assert adapter.missing_requirements({}, {"input", "actual_output"}) == {"context"}


def test_json_correctness_needs_no_judge_and_follows_json_schema():
    from app.evals.deepeval import score_metric
    from app.evals.samples import SingleTurnSample

    schema = {
        "type": "object",
        "properties": {"n": {"type": "integer"}, "o": {"type": "object", "additionalProperties": False}},
        "required": ["n"],
    }

    def score(answer):
        return score_metric(
            "json_correctness",
            SingleTurnSample(input="q", actual_output=answer),
            None,
            {"expected_schema": schema, "strict_mode": True, "threshold": 0.5},
        )

    assert score('{"n": 1.0, "extra": true}').score == 1.0
    assert score('{"n": 1, "o": {"x": 1}}').score == 0.0
    invalid = score('{"n": "1"}')
    assert (invalid.score, invalid.passed) == (0.0, False)
    assert "valid integer" in invalid.reason


def test_semantic_similarity_floors_a_negative_cosine(monkeypatch):
    from app.evals.registry import METRICS
    from app.evals.samples import SingleTurnSample
    from tests.test_remaining_metrics import _ragas

    _ragas(monkeypatch, -0.2)
    row = SingleTurnSample(input="q", actual_output="a", expected_output="b")
    result = METRICS["ragas.semantic_similarity"].score(row, _judge_config(), {"threshold": 0.5})
    assert (result.score, result.passed) == (0.0, False)


def _judge_config():
    from app.evals.base import JudgeConfig

    return JudgeConfig("openai", "judge", "key")


@pytest.mark.parametrize("name", ["context_precision", "context_recall", "factual_correctness"])
def test_reference_metrics_refuse_a_blank_expected_output(monkeypatch, name):
    from app.evals import ragas
    from app.evals.samples import SingleTurnSample

    monkeypatch.setattr(ragas, "_make_metric", lambda *args: pytest.fail("built a judge"))
    row = SingleTurnSample(
        input="q", actual_output="a", expected_output="  ", retrieval_contexts=["c"]
    )
    with pytest.raises(ValueError, match="needs an expected output"):
        ragas.score_metric(name, row, _judge_config(), {})


@pytest.mark.parametrize(
    ("provider", "model", "expected"),
    [
        ("openai", "gpt-4.1-mini", {"max_tokens": 8192, "temperature": 0.01}),
        ("openai", "o3-mini", {"max_completion_tokens": 8192}),
        ("openai", "gpt-5.2", {"max_completion_tokens": 8192}),
        ("openai_compatible", "qwen3-32b", {"max_tokens": 8192, "temperature": 0.01}),
        ("openai_compatible", "openai/gpt-5", {"max_tokens": 8192}),
        ("anthropic", "claude-sonnet-4-5", {"max_tokens": 8192, "temperature": 0.01}),
        ("anthropic", "claude-opus-5", {"max_tokens": 8192}),
        ("anthropic", "claude-unknown", {"max_tokens": 8192}),
    ],
)
def test_deepeval_judge_pins_temperature_where_the_model_accepts_it(
    monkeypatch, provider, model, expected
):
    from app.config import settings
    from app.evals.base import JudgeConfig
    from app.evals.judges import _sampling_args

    monkeypatch.setattr(settings, "judge_max_tokens", 8192)
    assert _sampling_args(JudgeConfig(provider, model, "key")) == expected
