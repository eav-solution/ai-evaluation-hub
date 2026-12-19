def _one_row_run(db, *, name="One row"):
    from app.models import Dataset, ProviderConnection, Run, User, Workspace
    from app.security import encrypt_secret

    user = User(
        email=f"{name.lower().replace(' ', '-')}@example.com", password_hash="x"
    )
    db.add(user)
    db.flush()
    workspace = Workspace(name=name, owner_id=user.id)
    db.add(workspace)
    db.flush()
    dataset = Dataset(
        workspace_id=workspace.id,
        name="Rows",
        format="json",
        row_count=1,
        storage_path=f"datasets/{workspace.id}/rows.json",
        schema_map={"input": "prompt", "actual_output": "answer"},
    )
    db.add(dataset)
    db.add(
        ProviderConnection(
            workspace_id=workspace.id,
            name="OpenAI",
            connection_type="openai",
            encrypted_key=encrypt_secret("sk-test"),
        )
    )
    db.flush()
    run = Run(
        workspace_id=workspace.id,
        dataset_id=dataset.id,
        name=name,
        mode="static",
        metric_config={"metrics": [{"key": "test.score", "threshold": 0.5}]},
        judge_config={"provider": "openai", "model": "model"},
        definition_snapshot={"schema_map": dict(dataset.schema_map)},
        progress_total=1,
    )
    db.add(run)
    db.commit()
    return run


def test_claim_cannot_adopt_replacement_workers_attempt(db):
    from sqlalchemy import event

    from app import tasks
    from app.db import SessionLocal
    from app.models import Run

    run_id = _one_row_run(db).id
    with SessionLocal() as first:
        @event.listens_for(first, "after_commit", once=True)
        def replace_worker(_session):
            with SessionLocal() as second:
                second.query(Run).filter_by(id=run_id, attempt=1).update(
                    {Run.status: "pending"}
                )
                second.commit()
                assert tasks._claim_work(second, Run, run_id)[1] == 2

        _, attempt = tasks._claim_work(first, Run, run_id)
        assert attempt == 1
        assert not tasks._lock_if_owner(first, run_id, attempt)


def test_normalizer_keeps_trusted_and_retrieval_contexts_distinct():
    from app.evals.normalizers import normalize_sample

    source = {
        "prompt": "question",
        "answer": "answer",
        "facts": "trusted",
        "documents": '["retrieved one", "retrieved two"]',
    }
    row = normalize_sample(
        "single_turn",
        source,
        {
            "input": "prompt",
            "actual_output": "answer",
            "context": "facts",
            "retrieval_contexts": "documents",
        },
    )
    assert row.context == ["trusted"]
    assert row.retrieval_contexts == ["retrieved one", "retrieved two"]

    legacy = normalize_sample(
        "single_turn",
        source,
        {
            "input": "prompt",
            "actual_output": "answer",
            "contexts": "documents",
        },
    )
    assert legacy.context is None
    assert legacy.retrieval_contexts == ["retrieved one", "retrieved two"]


def test_worker_scores_rows_and_builds_summaries(db, monkeypatch):
    from app import storage
    from app.evals.base import CallableAdapter, MetricScore
    from app.models import (
        Dataset,
        Membership,
        ProviderConnection,
        Run,
        RunResult,
        RunSummary,
        User,
        Workspace,
    )
    from app.security import encrypt_secret

    user = User(email="worker@example.com", password_hash="x")
    db.add(user)
    db.flush()
    workspace = Workspace(name="Worker", owner_id=user.id)
    db.add(workspace)
    db.flush()
    db.add(Membership(user_id=user.id, workspace_id=workspace.id, role="owner"))
    dataset = Dataset(
        workspace_id=workspace.id,
        name="Rows",
        format="json",
        row_count=2,
        storage_path=f"datasets/{workspace.id}/rows.json",
        schema_map={"input": "prompt", "actual_output": "answer"},
    )
    db.add(dataset)
    db.add(
        ProviderConnection(
            workspace_id=workspace.id,
            name="OpenAI",
            connection_type="openai",
            encrypted_key=encrypt_secret("sk-test"),
        )
    )
    db.flush()
    run = Run(
        workspace_id=workspace.id,
        dataset_id=dataset.id,
        name="Worker run",
        mode="static",
        metric_config={
            "metrics": [
                {"key": "test.good", "threshold": 0.5},
                {"key": "test.bad", "threshold": 0.5},
                {"key": "test.other", "threshold": 0.5},
            ]
        },
        judge_config={"provider": "openai", "model": "model"},
        definition_snapshot={
            "schema_map": {"input": "prompt", "actual_output": "answer"}
        },
        progress_total=2,
    )
    db.add(run)
    db.commit()
    original_storage_path = dataset.storage_path
    run.definition_snapshot = {
        **run.definition_snapshot,
        "dataset": {
            "storage_path": original_storage_path,
            "format": "json",
        },
    }
    dataset.schema_map = {
        "input": "changed_prompt",
        "actual_output": "changed_answer",
    }
    dataset.storage_path = f"datasets/{workspace.id}/replacement.csv"
    dataset.format = "csv"
    db.commit()

    requested_keys = []

    def get_snapshot_object(key):
        requested_keys.append(key)
        return (
            b'[{"prompt":"one","answer":"a","changed_prompt":"wrong-one",'
            b'"changed_answer":"wrong-a"},{"prompt":"two","answer":"b",'
            b'"changed_prompt":"wrong-two","changed_answer":"wrong-b"}]'
        )

    monkeypatch.setattr(
        storage,
        "get_object",
        get_snapshot_object,
    )
    scorer_calls = []

    def score_good(row, judge, config):
        scorer_calls.append(("test.good", row.input))
        return MetricScore(
            "test.good",
            0.8,
            "ok",
            True,
            usage={"input_tokens": 2, "output_tokens": 1},
            estimated_cost=0.001,
        )

    def score_bad(row, judge, config):
        scorer_calls.append(("test.bad", row.input))
        raise RuntimeError("metric failed")

    def score_other(row, judge, config):
        scorer_calls.append(("test.other", row.input))
        return MetricScore(
            "test.other",
            0.6,
            "ok",
            True,
            usage={"input_tokens": 3, "output_tokens": 4},
            estimated_cost=0.002,
        )

    good = CallableAdapter(
        key="test.good",
        framework="test",
        display_name="Good",
        description="Good",
        requires=frozenset(),
        scorer=score_good,
    )
    bad = CallableAdapter(
        key="test.bad",
        framework="test",
        display_name="Bad",
        description="Bad",
        requires=frozenset(),
        scorer=score_bad,
    )
    other = CallableAdapter(
        key="test.other",
        framework="test",
        display_name="Other",
        description="Other",
        requires=frozenset(),
        scorer=score_other,
    )

    from app import tasks

    monkeypatch.setattr(
        tasks,
        "METRICS",
        {"test.good": good, "test.bad": bad, "test.other": other},
    )
    tasks.evaluate_run.run(run.id)
    db.expire_all()

    assert db.get(Run, run.id).status == "completed"
    assert db.get(Run, run.id).progress_done == 2
    results = db.query(RunResult).order_by(RunResult.row_index).all()
    assert len(results) == 2
    assert results[0].input == "one"
    assert results[0].actual == "a"
    assert results[0].details is None
    assert results[0].usage == {"input_tokens": 5, "output_tokens": 5}
    assert results[0].estimated_cost == 0.003
    assert requested_keys == [original_storage_path]
    assert results[0].scores["test.good"]["score"] == 0.8
    assert results[0].scores["test.bad"]["error"] == "metric failed"
    summary = db.query(RunSummary).filter_by(metric_key="test.good").one()
    assert summary.mean == 0.8
    assert summary.pass_rate == 1.0
    stored_run = db.get(Run, run.id)
    stored_run.status = "pending"
    stored_run.finished_at = None
    db.commit()
    tasks.evaluate_run.run(run.id)
    db.expire_all()
    assert db.get(Run, run.id).attempt == 2
    assert scorer_calls == [
        ("test.good", "one"),
        ("test.bad", "one"),
        ("test.other", "one"),
        ("test.good", "two"),
        ("test.bad", "two"),
        ("test.other", "two"),
    ]


def test_worker_revalidates_config_and_reapplies_defaults(db, monkeypatch):
    from pydantic import ConfigDict, Field

    from app import storage, tasks
    from app.evals.base import CallableAdapter, MetricConfig, MetricScore
    from app.models import Run, RunSummary

    class TestConfig(MetricConfig):
        model_config = ConfigDict(extra="forbid")
        threshold: float = Field(default=0.7, ge=0, le=1)
        include_reason: bool = True

    run = _one_row_run(db, name="Revalidated config")
    run.metric_config = {
        "metrics": [
            {
                "key": "test.score",
                "threshold": None,
                "include_reason": None,
            }
        ]
    }
    db.commit()
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    received = []

    def score(row, judge, config):
        received.append(config)
        return MetricScore("test.score", 0.9, "ok", True)

    adapter = CallableAdapter(
        key="test.score",
        framework="test",
        display_name="Score",
        description="Score",
        requires=frozenset(),
        scorer=score,
        config_model=TestConfig,
    )
    monkeypatch.setattr(tasks, "METRICS", {"test.score": adapter})

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    assert db.get(Run, run.id).status == "completed"
    assert received == [{"threshold": 0.7, "include_reason": True}]
    assert db.query(RunSummary).filter_by(run_id=run.id).one().threshold == 0.7


def test_worker_ignores_only_legacy_rubric_for_non_geval_metric(db, monkeypatch):
    from app import storage, tasks
    from app.evals.base import CallableAdapter, DeepEvalMetricConfig, MetricScore
    from app.models import Run

    run = _one_row_run(db, name="Legacy non-G-Eval rubric")
    run.metric_config = {
        "metrics": [
            {
                "key": "test.score",
                "threshold": 0.5,
                "rubric": "Historical value ignored by this metric",
            }
        ]
    }
    db.commit()
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    received = []
    adapter = CallableAdapter(
        key="test.score",
        framework="test",
        display_name="Score",
        description="Score",
        requires=frozenset(),
        scorer=lambda row, judge, config: received.append(config)
        or MetricScore("test.score", 0.9, "ok", True),
        config_model=DeepEvalMetricConfig,
    )
    monkeypatch.setattr(tasks, "METRICS", {"test.score": adapter})

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    assert db.get(Run, run.id).status == "completed"
    assert received == [
        {
            "threshold": 0.5,
            "include_reason": True,
            "strict_mode": False,
        }
    ]


def test_worker_rejects_unknown_immutable_config_before_scorer(db, monkeypatch):
    from app import storage, tasks
    from app.evals.base import CallableAdapter, MetricScore
    from app.models import Run

    run = _one_row_run(db, name="Invalid immutable config")
    run.metric_config = {
        "metrics": [{"key": "test.score", "threshold": 0.5, "unknown": True}]
    }
    db.commit()
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    calls = []
    adapter = CallableAdapter(
        key="test.score",
        framework="test",
        display_name="Score",
        description="Score",
        requires=frozenset(),
        scorer=lambda row, judge, config: calls.append(row)
        or MetricScore("test.score", 0.9, "ok", True),
    )
    monkeypatch.setattr(tasks, "METRICS", {"test.score": adapter})

    tasks.evaluate_run.run(run.id)
    db.expire_all()

    stored = db.get(Run, run.id)
    assert stored.status == "failed"
    assert "unknown" in stored.error.lower()
    assert calls == []


def test_dispatch_outbox_event_enqueues_evaluation(db, monkeypatch):
    from app import tasks
    from app.models import OutboxEvent

    event = OutboxEvent(
        kind="evaluate_run",
        dedupe_key="evaluation:run-1",
        payload={"run_id": "run-1"},
    )
    db.add(event)
    db.commit()
    event_id = event.id
    published = []
    monkeypatch.setattr(
        tasks.evaluate_run,
        "apply_async",
        lambda **kwargs: published.append(kwargs),
    )

    assert tasks.dispatch_outbox_event(event_id) is True
    assert published == [{"args": ["run-1"], "task_id": f"evaluation-{event_id}"}]
    db.expire_all()
    assert db.get(OutboxEvent, event_id) is None


def test_recovery_resumes_without_repeating_interrupted_metric(db, monkeypatch):
    from datetime import datetime, timedelta, timezone

    import pytest

    from app import storage, tasks
    from app.evals.base import CallableAdapter
    from app.models import Run, RunResult

    run = _one_row_run(db, name="Interrupted metric")
    monkeypatch.setattr(
        storage,
        "get_object",
        lambda key: b'[{"prompt":"one","answer":"a"}]',
    )
    calls = []

    def crash(row, judge, config):
        calls.append(row.input)
        raise SystemExit("worker stopped")

    adapter = CallableAdapter(
        key="test.score",
        framework="test",
        display_name="Score",
        description="Score",
        requires=frozenset(),
        scorer=crash,
    )
    monkeypatch.setattr(tasks, "METRICS", {"test.score": adapter})

    with pytest.raises(SystemExit, match="worker stopped"):
        tasks.evaluate_run.run(run.id)

    db.expire_all()
    checkpoint = db.query(RunResult).filter_by(run_id=run.id).one()
    assert checkpoint.scores["test.score"]["in_progress"] is True
    # Pending, not failed: only recovery or cancel writes the interruption.
    assert checkpoint.scores["test.score"]["error"] is None
    stored_run = db.get(Run, run.id)
    stored_run.heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()
    monkeypatch.setattr(tasks, "dispatch_outbox_event", lambda event_id: True)
    tasks.recover_stale_evaluation_runs()
    tasks.evaluate_run.run(run.id)

    db.expire_all()
    stored_run = db.get(Run, run.id)
    checkpoint = db.query(RunResult).filter_by(run_id=run.id).one()
    assert calls == ["one"]
    assert stored_run.status == "failed"
    assert checkpoint.scores["test.score"]["in_progress"] is False
    assert "interrupted" in checkpoint.scores["test.score"]["error"].lower()


def test_recover_stale_evaluation_run_requeues_outbox(db, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.models import OutboxEvent, Run

    run = _one_row_run(db, name="Stale evaluation")
    run.status = "running"
    run.attempt = 1
    run.heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()
    dispatched = []
    monkeypatch.setattr(tasks, "dispatch_outbox_event", dispatched.append)

    tasks.recover_stale_evaluation_runs()

    db.expire_all()
    stored_run = db.get(Run, run.id)
    event = db.query(OutboxEvent).filter_by(dedupe_key=f"evaluation:{run.id}").one()
    assert stored_run.status == "pending"
    # A pending row's heartbeat records when it was last dispatched.
    assert stored_run.heartbeat_at is not None
    assert event.payload == {"run_id": run.id}
    assert dispatched == [event.id]


def _score_adapter(scorer):
    from app.evals.base import CallableAdapter

    return CallableAdapter(
        key="test.score",
        framework="test",
        display_name="Score",
        description="Score",
        requires=frozenset(),
        scorer=scorer,
    )


def test_stale_worker_cannot_commit_score_after_takeover(
    db, monkeypatch, wait_for_lock_wait
):
    from concurrent.futures import ThreadPoolExecutor

    from app import storage, tasks
    from app.db import SessionLocal
    from app.evals.base import MetricScore
    from app.models import Run, RunResult, RunSummary

    run = _one_row_run(db, name="Takeover")
    run_id = run.id
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    takeover = {}

    def score(row, judge, config):
        # Another worker takes the run over (attempt 2) while this one
        # scores; its transaction holds the run row until the test commits.
        other = SessionLocal()
        other.query(Run).filter_by(id=run_id).update(
            {Run.attempt: Run.attempt + 1}, synchronize_session=False
        )
        takeover["session"] = other
        return MetricScore("test.score", 0.9, "stale", True)

    monkeypatch.setattr(tasks, "METRICS", {"test.score": _score_adapter(score)})
    with ThreadPoolExecutor(max_workers=1) as executor:
        worker = executor.submit(tasks.evaluate_run.run, run_id)
        wait_for_lock_wait()
        takeover["session"].commit()
        takeover["session"].close()
        worker.result(timeout=10)

    db.expire_all()
    stored = db.get(Run, run_id)
    result = db.query(RunResult).filter_by(run_id=run_id).one()
    assert (stored.status, stored.attempt) == ("running", 2)
    assert result.scores["test.score"]["score"] is None
    assert db.query(RunSummary).filter_by(run_id=run_id).count() == 0


def test_finish_run_discards_pending_writes_when_ownership_lost(db):
    from app import tasks
    from app.models import Run, RunSummary

    run = _one_row_run(db, name="Lost owner")
    run.status = "running"
    run.attempt = 2
    db.commit()
    db.add(
        RunSummary(
            workspace_id=run.workspace_id,
            run_id=run.id,
            metric_key="test.score",
            mean=1.0,
            min=1.0,
            max=1.0,
            p50=1.0,
        )
    )

    assert tasks._finish_run(db, run.id, 1, {Run.status: "completed"}) is False

    db.expire_all()
    assert db.get(Run, run.id).status == "running"
    assert db.query(RunSummary).filter_by(run_id=run.id).count() == 0


def test_heartbeat_refreshes_only_for_owning_attempt(db):
    import time
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.models import Run

    run = _one_row_run(db, name="Heartbeat")
    stale = datetime.now(timezone.utc) - timedelta(hours=1)
    run.status = "running"
    run.attempt = 1
    run.heartbeat_at = stale
    db.commit()

    with tasks._heartbeat_while_scoring(run.id, 1, 0.01):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            db.expire_all()
            if db.get(Run, run.id).heartbeat_at > stale:
                break
            time.sleep(0.01)
    assert db.get(Run, run.id).heartbeat_at > stale

    db.get(Run, run.id).heartbeat_at = stale
    db.commit()
    with tasks._heartbeat_while_scoring(run.id, 2, 0.01):
        time.sleep(0.05)
    db.expire_all()
    assert db.get(Run, run.id).heartbeat_at == stale


def test_failed_metric_still_records_cost(db, monkeypatch):
    from app import storage, tasks
    from app.evals.base import MetricScoringError
    from app.models import RunResult

    run = _one_row_run(db, name="Failed metric cost")
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )

    def score(row, judge, config):
        raise MetricScoringError(
            "truncated", {"input_tokens": 5, "output_tokens": 0}, 0.002
        )

    monkeypatch.setattr(tasks, "METRICS", {"test.score": _score_adapter(score)})
    tasks.evaluate_run.run(run.id)

    db.expire_all()
    result = db.query(RunResult).filter_by(run_id=run.id).one()
    assert result.scores["test.score"]["error"] == "truncated"
    assert result.usage == {"input_tokens": 5, "output_tokens": 0}
    assert result.estimated_cost == 0.002


def test_progress_counts_each_row_once(db, monkeypatch):
    import json

    from app import storage, tasks
    from app.evals.base import MetricScore
    from app.models import Run

    run = _one_row_run(db, name="Progress")
    rows = [{"prompt": f"q{index}", "answer": "a"} for index in range(30)]
    monkeypatch.setattr(storage, "get_object", lambda key: json.dumps(rows).encode())
    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.score": _score_adapter(
                lambda row, judge, config: MetricScore("test.score", 1.0, "ok", True)
            )
        },
    )
    checks = []
    original = tasks._result_complete
    monkeypatch.setattr(
        tasks,
        "_result_complete",
        lambda *args: checks.append(1) or original(*args),
    )

    tasks.evaluate_run.run(run.id)

    db.expire_all()
    assert db.get(Run, run.id).progress_done == 30
    # Linear: rescanning every stored row after each row is quadratic (465).
    assert len(checks) <= 2 * len(rows)


def test_recover_pending_run_whose_message_was_lost(db, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.models import OutboxEvent, Run

    lost = _one_row_run(db, name="Lost message")
    lost.created_at = datetime.now(timezone.utc) - timedelta(hours=1)
    fresh = _one_row_run(db, name="Fresh pending")
    db.commit()
    dispatched = []
    monkeypatch.setattr(tasks, "dispatch_outbox_event", dispatched.append)

    tasks.recover_stale_evaluation_runs()
    tasks.recover_stale_evaluation_runs()

    db.expire_all()
    event = db.query(OutboxEvent).filter_by(dedupe_key=f"evaluation:{lost.id}").one()
    assert event.kind == "evaluate_run"
    assert event.payload == {"run_id": lost.id}
    # Queued once: the second pass sees the event still waiting.
    assert dispatched == [event.id]
    assert db.get(Run, lost.id).status == "pending"
    assert (
        db.query(OutboxEvent).filter_by(dedupe_key=f"evaluation:{fresh.id}").count()
        == 0
    )


def test_worker_never_loads_response_snapshots(db, monkeypatch):
    from sqlalchemy import event

    from app import storage, tasks
    from app.db import engine
    from app.evals.base import MetricScore
    from app.models import Run

    run = _one_row_run(db, name="Snapshot")
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.score": _score_adapter(
                lambda row, judge, config: MetricScore("test.score", 1.0, "ok", True)
            )
        },
    )
    statements = []

    def record(_conn, _cursor, statement, *_args):
        statements.append(statement)

    event.listen(engine, "before_cursor_execute", record)
    try:
        tasks.evaluate_run.run(run.id)
    finally:
        event.remove(engine, "before_cursor_execute", record)

    db.expire_all()
    assert db.get(Run, run.id).status == "completed"
    reads = [sql for sql in statements if sql.lstrip().startswith("SELECT")]
    assert any("FROM run_results" in sql for sql in reads)
    assert not any("response_snapshot" in sql for sql in reads)


def test_lost_pending_run_is_resent_once_per_lease(db, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.models import OutboxEvent, Run

    run = _one_row_run(db, name="Long queue")
    run.created_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()
    sent = []

    def publish(event_id):
        # The broker took the message: the event is gone, the run still queued.
        sent.append(event_id)
        db.query(OutboxEvent).filter_by(id=event_id).delete()
        db.commit()

    monkeypatch.setattr(tasks, "dispatch_outbox_event", publish)
    tasks.recover_stale_evaluation_runs()
    tasks.recover_stale_evaluation_runs()
    assert len(sent) == 1

    db.expire_all()
    db.get(Run, run.id).heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()
    tasks.recover_stale_evaluation_runs()
    assert len(sent) == 2


def test_takeover_right_after_claim_leaves_stale_worker_idle(db, monkeypatch):
    from sqlalchemy import event

    from app import storage, tasks
    from app.db import SessionLocal
    from app.evals.base import MetricScore
    from app.models import Run, RunResult

    run_id = _one_row_run(db, name="Claim takeover").id
    monkeypatch.setattr(
        storage, "get_object", lambda key: b'[{"prompt":"one","answer":"a"}]'
    )
    calls = []
    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.score": _score_adapter(
                lambda row, judge, config: calls.append(row)
                or MetricScore("test.score", 1.0, "ok", True)
            )
        },
    )

    @event.listens_for(SessionLocal, "after_commit", once=True)
    def recover_and_reclaim(_session):
        # Recovery and a second worker win the run right after the claim.
        with SessionLocal() as other:
            other.query(Run).filter_by(id=run_id).update({Run.status: "pending"})
            other.commit()
            assert tasks._claim_work(other, Run, run_id)[1] == 2

    try:
        tasks.evaluate_run.run(run_id)
    finally:
        if event.contains(SessionLocal, "after_commit", recover_and_reclaim):
            event.remove(SessionLocal, "after_commit", recover_and_reclaim)
    assert calls == []
    assert db.query(RunResult).filter_by(run_id=run_id).count() == 0

    # The worker that holds attempt 2 runs the row to completion.
    monkeypatch.setattr(
        tasks, "_claim_work", lambda session, model, item_id: (session.get(model, item_id), 2)
    )
    tasks.evaluate_run.run(run_id)
    db.expire_all()
    stored = db.get(Run, run_id)
    assert (stored.status, stored.attempt) == ("completed", 2)
    assert len(calls) == 1


def test_concurrent_claims_of_one_run_have_one_winner(db, wait_for_lock_wait):
    from concurrent.futures import ThreadPoolExecutor

    from sqlalchemy import event

    from app import tasks
    from app.db import SessionLocal
    from app.models import Run

    run_id = _one_row_run(db, name="Claim race").id
    with ThreadPoolExecutor(max_workers=1) as executor, SessionLocal() as first, SessionLocal() as second:
        losing = {}

        @event.listens_for(first, "before_commit", once=True)
        def race(_session):
            # The second claim blocks on the first one's uncommitted UPDATE.
            losing["claim"] = executor.submit(tasks._claim_work, second, Run, run_id)
            wait_for_lock_wait()

        assert tasks._claim_work(first, Run, run_id)[1] == 1
        assert losing["claim"].result(timeout=10) is None

    db.expire_all()
    stored = db.get(Run, run_id)
    assert (stored.status, stored.attempt) == ("running", 1)


def test_summaries_count_errored_rows_and_keep_fully_errored_metrics(
    db, monkeypatch
):
    import json
    from dataclasses import replace

    from app import storage, tasks
    from app.evals.base import MetricScore
    from app.models import Run, RunSummary

    run = _one_row_run(db, name="Honest summary")
    run.metric_config = {
        "metrics": [
            {"key": "test.score", "threshold": 0.5},
            {"key": "test.broken", "threshold": 0.5},
        ]
    }
    db.commit()
    rows = [
        {"prompt": "one", "answer": "a"},
        {"prompt": "two", "answer": "b"},
        {"prompt": "three", "answer": "c"},
        {"prompt": "four"},  # no answer: the whole row errors
    ]
    monkeypatch.setattr(storage, "get_object", lambda key: json.dumps(rows).encode())

    def score(row, judge, config):
        if row.input != "one":
            raise RuntimeError("judge timed out")
        return MetricScore("test.score", 0.9, "ok", True)

    def broken(row, judge, config):
        raise RuntimeError("always fails")

    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.score": _score_adapter(score),
            "test.broken": replace(_score_adapter(broken), key="test.broken"),
        },
    )

    tasks.evaluate_run.run(run.id)

    db.expire_all()
    assert db.get(Run, run.id).status == "completed"  # status rules unchanged
    summaries = {
        item.metric_key: item
        for item in db.query(RunSummary).filter_by(run_id=run.id)
    }
    scored = summaries["test.score"]
    # One of four rows scored: the pass rate is over that row, and says so.
    assert (scored.mean, scored.pass_rate) == (0.9, 1.0)
    assert (scored.scored_count, scored.errored_count) == (1, 3)
    broken_summary = summaries["test.broken"]
    assert broken_summary.mean is None and broken_summary.p50 is None
    assert broken_summary.pass_rate is None
    assert broken_summary.threshold == 0.5
    assert (broken_summary.scored_count, broken_summary.errored_count) == (0, 4)


def test_run_failing_midway_keeps_summaries_of_scored_rows(db, monkeypatch):
    import json

    from app import storage, tasks
    from app.evals.base import MetricScore
    from app.models import Run, RunSummary

    run = _one_row_run(db, name="Fails midway")
    rows = [{"prompt": "one", "answer": "a"}, {"prompt": "two", "answer": "b"}]
    monkeypatch.setattr(storage, "get_object", lambda key: json.dumps(rows).encode())
    monkeypatch.setattr(
        tasks,
        "METRICS",
        {
            "test.score": _score_adapter(
                lambda row, judge, config: MetricScore("test.score", 0.7, "ok", True)
            )
        },
    )
    original = tasks._write_result_sample

    def write(result, sample):
        if sample.input == "two":
            raise RuntimeError("storage went away")
        original(result, sample)

    monkeypatch.setattr(tasks, "_write_result_sample", write)

    tasks.evaluate_run.run(run.id)

    db.expire_all()
    stored = db.get(Run, run.id)
    assert stored.status == "failed"
    assert stored.error == "storage went away"
    summary = db.query(RunSummary).filter_by(run_id=run.id).one()
    assert (summary.mean, summary.scored_count, summary.errored_count) == (0.7, 1, 0)


def test_row_errors_do_not_expose_pydantic_internals():
    from app.evals.normalizers import normalize_sample
    from app.tasks import _error_text

    try:
        normalize_sample(
            "agent_trace",
            {"i": "x", "a": "y", "t": '[{"bad": 1}]'},
            {"input": "i", "actual_output": "a", "agent_trace": "t"},
        )
    except Exception as exc:
        message = _error_text(exc)
    else:
        raise AssertionError("expected a validation error")

    assert message == (
        "agent_trace.0.type: Field required; "
        "agent_trace.0.bad: Extra inputs are not permitted"
    )
    assert _error_text(ValueError("Mapped input value is missing")) == (
        "Mapped input value is missing"
    )
