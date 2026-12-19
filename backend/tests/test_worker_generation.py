from app.documents import text_storage_key

DOC_TEXT = "EvalHub evaluates AI systems with configurable metrics. " * 40


def _setup(db, object_store, *, mode="chunk", requested=4):
    from app.models import Document, GenerationJob, Membership, ProviderConnection, User, Workspace
    from app.security import encrypt_secret

    user = User(email=f"gen-worker-{mode}-{requested}@example.com", password_hash="x")
    db.add(user)
    db.flush()
    workspace = Workspace(name="Gen worker", owner_id=user.id)
    db.add(workspace)
    db.flush()
    db.add(Membership(user_id=user.id, workspace_id=workspace.id, role="owner"))
    db.add(
        ProviderConnection(
            workspace_id=workspace.id,
            name="OpenAI",
            connection_type="openai",
            encrypted_key=encrypt_secret("sk-test"),
        )
    )
    document = Document(
        workspace_id=workspace.id,
        filename="guide.txt",
        format="txt",
        size_bytes=len(DOC_TEXT),
        storage_path=f"documents/{workspace.id}/doc.txt",
        char_count=len(DOC_TEXT),
        chunk_count=2,
    )
    db.add(document)
    db.flush()
    object_store[text_storage_key(workspace.id, document.id)] = DOC_TEXT.encode()
    job = GenerationJob(
        workspace_id=workspace.id,
        name="Job",
        document_ids=[document.id],
        mode=mode,
        requested_count=requested,
        max_count=6,
        generator_config={"provider": "openai", "model": "gpt-test"},
        options={"questions_per_chunk": 3, "language": None},
    )
    db.add(job)
    db.commit()
    return workspace, document, job


def test_generate_dataset_chunk_mode_happy_path(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(db, object_store)
    calls = []

    def fake_generate(text, count, config, language=None):
        calls.append(count)
        return [
            generation.QAItem(
                question=f"Question {len(calls)}-{index}?",
                answer="Answer.",
                context="ignored in chunk mode",
            )
            for index in range(count)
        ]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert saved.generated_count == 4
    assert saved.progress_done == saved.progress_total
    records = (
        db.query(GenerationRecord)
        .filter_by(job_id=job.id)
        .order_by(GenerationRecord.record_index)
        .all()
    )
    assert len(records) == 4
    # chunk mode: contexts is the chunk text, not the LLM's context field
    assert records[0].contexts[0].startswith("EvalHub evaluates")
    assert records[0].source["document_id"] == document.id
    assert records[0].source["chunk_index"] == 0


def test_generate_dataset_document_mode_uses_llm_context(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(db, object_store, mode="document", requested=2)

    def fake_generate(text, count, config, language=None):
        return [
            generation.QAItem(question=f"Q{index}?", answer="A.", context="verbatim excerpt")
            for index in range(count)
        ]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job.id)

    records = db.query(GenerationRecord).filter_by(job_id=job.id).all()
    assert len(records) == 2
    assert records[0].contexts == ["verbatim excerpt"]
    assert records[0].source["chunk_index"] is None
    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert saved.progress_total == 1


def test_generate_dataset_drops_duplicate_questions(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.models import GenerationJob

    workspace, document, job = _setup(db, object_store)

    def fake_generate(text, count, config, language=None):
        return [
            generation.QAItem(question="Same  QUESTION?", answer="A.", context="")
            for _ in range(count)
        ]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert saved.generated_count == 1


def test_generate_dataset_continues_after_unit_failure(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.models import GenerationJob

    workspace, document, job = _setup(db, object_store)
    calls = []

    def fake_generate(text, count, config, language=None):
        calls.append(count)
        if len(calls) == 1:
            raise RuntimeError("provider exploded")
        return [generation.QAItem(question=f"Q{len(calls)}?", answer="A.", context="")]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert saved.generated_count >= 1
    assert len(saved.unit_errors) == 1
    assert "provider exploded" in saved.unit_errors[0]["error"]
    assert saved.error is None


def test_generate_dataset_fails_when_all_units_fail(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.models import GenerationJob

    workspace, document, job = _setup(db, object_store)

    def fake_generate(text, count, config, language=None):
        raise RuntimeError("always broken")

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "failed"
    assert saved.error == "All generation units failed"


def test_generate_dataset_fails_without_provider_key(db, object_store, monkeypatch):
    from app import tasks
    from app.models import GenerationJob, ProviderConnection

    workspace, document, job = _setup(db, object_store)
    db.query(ProviderConnection).filter_by(workspace_id=workspace.id).delete()
    db.commit()

    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "failed"
    assert "provider connection" in saved.error


def test_generate_dataset_stops_on_cancellation(db, object_store, monkeypatch):
    from app import generation, tasks
    from app.db import SessionLocal
    from app.models import GenerationJob

    workspace, document, job = _setup(
        db, object_store, mode="document", requested=2
    )
    job_id = job.id

    def fake_generate(text, count, config, language=None):
        cancel_db = SessionLocal()
        other = cancel_db.get(GenerationJob, job_id)
        other.status = "cancelled"
        cancel_db.commit()
        cancel_db.close()
        return [generation.QAItem(question="Q?", answer="A.", context="")]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job_id)

    saved = db.get(GenerationJob, job_id)
    db.refresh(saved)
    assert saved.status == "cancelled"
    assert saved.progress_done <= 1


def test_generate_dataset_preserves_cancellation_when_unit_raises(
    db, object_store, monkeypatch
):
    from app import generation, tasks
    from app.db import SessionLocal
    from app.models import GenerationJob

    workspace, document, job = _setup(
        db, object_store, mode="document", requested=2
    )
    job_id = job.id

    def fake_generate(text, count, config, language=None):
        cancel_db = SessionLocal()
        other = cancel_db.get(GenerationJob, job_id)
        other.status = "cancelled"
        cancel_db.commit()
        cancel_db.close()
        raise RuntimeError("provider failed after cancellation")

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    tasks.generate_dataset(job_id)

    saved = db.get(GenerationJob, job_id)
    db.refresh(saved)
    assert saved.status == "cancelled"
    assert saved.error is None


def test_generate_dataset_ignores_redelivery_after_completion(
    db, object_store, monkeypatch
):
    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(db, object_store)
    job.status = "completed"
    job.generated_count = 1
    db.add(
        GenerationRecord(
            workspace_id=workspace.id,
            job_id=job.id,
            record_index=0,
            question="Reviewed question?",
            answer="Reviewed answer.",
            contexts=["Reviewed context."],
            source={"document_id": document.id, "chunk_index": 0},
        )
    )
    db.commit()

    monkeypatch.setattr(
        generation,
        "generate_qa",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError("completed job must not rerun")
        ),
    )
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    records = db.query(GenerationRecord).filter_by(job_id=job.id).all()
    assert saved.status == "completed"
    assert saved.generated_count == 1
    assert [record.question for record in records] == ["Reviewed question?"]


def test_generation_claim_cannot_adopt_replacement_attempt(db, object_store, monkeypatch):
    from sqlalchemy import event

    from app import generation, tasks
    from app.db import SessionLocal
    from app.models import GenerationJob

    _, _, job = _setup(db, object_store, mode="document", requested=1)
    first = SessionLocal()

    @event.listens_for(first, "after_commit", once=True)
    def replace_worker(_session):
        with SessionLocal() as second:
            assert second.query(GenerationJob).filter_by(id=job.id, attempt=1).update(
                {GenerationJob.attempt: 2}
            ) == 1
            second.commit()

    calls = []
    monkeypatch.setattr(tasks, "SessionLocal", lambda: first)
    monkeypatch.setattr(generation, "generate_qa", lambda *args: calls.append(args))
    tasks.generate_dataset.run(job.id)
    db.refresh(job)
    assert calls == []
    assert (job.status, job.attempt) == ("running", 2)


def test_generate_dataset_claims_pending_job_once(db, object_store, monkeypatch):
    import threading
    from concurrent.futures import ThreadPoolExecutor

    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(
        db, object_store, mode="document", requested=1
    )
    entered = threading.Event()
    release = threading.Event()
    calls = []

    def fake_generate(text, count, config, language=None):
        calls.append(count)
        entered.set()
        assert release.wait(timeout=5)
        return [generation.QAItem(question="Once?", answer="A.", context="ctx")]

    monkeypatch.setattr(generation, "generate_qa", fake_generate)
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(tasks.generate_dataset, job.id)
        assert entered.wait(timeout=5)
        second = executor.submit(tasks.generate_dataset, job.id)
        second.result(timeout=5)
        release.set()
        first.result(timeout=5)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert calls == [1]
    assert db.query(GenerationRecord).filter_by(job_id=job.id).count() == 1


def test_document_mode_skips_items_without_supporting_context(
    db, object_store, monkeypatch
):
    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(
        db, object_store, mode="document", requested=1
    )

    monkeypatch.setattr(
        generation,
        "generate_qa",
        lambda *args, **kwargs: [
            generation.QAItem(question="Unsupported?", answer="A.", context="")
        ],
    )
    tasks.generate_dataset(job.id)

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "failed"
    assert saved.generated_count == 0
    assert saved.unit_errors == [
        {"unit": 0, "error": "No generated records had supporting context"}
    ]
    assert db.query(GenerationRecord).filter_by(job_id=job.id).count() == 0


def test_recover_stale_generation_job(db, object_store, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from app import generation, tasks
    from app.models import GenerationJob

    workspace, document, job = _setup(
        db, object_store, mode="document", requested=1
    )
    job.status = "running"
    job.attempt = 1
    job.heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()

    monkeypatch.setattr(
        generation,
        "generate_qa",
        lambda *args, **kwargs: [
            generation.QAItem(question="Recovered?", answer="Yes.", context="ctx")
        ],
    )
    tasks.recover_stale_generation_jobs()

    saved = db.get(GenerationJob, job.id)
    db.refresh(saved)
    assert saved.status == "completed"
    assert saved.attempt == 2
    assert saved.generated_count == 1


def test_recovery_republishes_when_dispatch_races_existing_event(
    db, object_store, monkeypatch
):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.db import SessionLocal
    from app.models import GenerationJob, OutboxEvent

    workspace, document, job = _setup(db, object_store)
    job.status = "running"
    job.attempt = 1
    job.heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    event = OutboxEvent(
        kind="generate_dataset",
        dedupe_key=f"generation:{job.id}",
        payload={"job_id": job.id},
    )
    db.add(event)
    db.commit()

    first_publish = threading.Event()
    release_publish = threading.Event()
    observed_statuses = []

    def fake_publish(args=None, **kwargs):
        check_db = SessionLocal()
        current = check_db.get(GenerationJob, args[0])
        observed_statuses.append(current.status)
        check_db.close()
        if len(observed_statuses) == 1:
            first_publish.set()
            assert release_publish.wait(timeout=5)

    monkeypatch.setattr(tasks.generate_dataset, "apply_async", fake_publish)
    with ThreadPoolExecutor(max_workers=2) as executor:
        dispatch = executor.submit(tasks.dispatch_outbox_event, event.id)
        assert first_publish.wait(timeout=5)
        recover = executor.submit(tasks.recover_stale_generation_jobs)
        threading.Event().wait(0.1)
        assert not recover.done()
        release_publish.set()
        assert dispatch.result(timeout=5) is True
        recover.result(timeout=5)

    assert observed_statuses == ["running", "pending"]


def test_recovered_job_resumes_after_finished_units(db, object_store, monkeypatch):
    from datetime import datetime, timedelta, timezone

    import pytest

    from app import generation, tasks
    from app.models import GenerationJob, GenerationRecord

    workspace, document, job = _setup(db, object_store)
    job_id = job.id
    first_calls = []

    def first_attempt(text, count, config, language=None):
        first_calls.append(text)
        if len(first_calls) == 2:
            raise SystemExit("worker stopped")
        return [generation.QAItem(question="Kept?", answer="A.", context="")]

    monkeypatch.setattr(generation, "generate_qa", first_attempt)
    with pytest.raises(SystemExit):
        tasks.generate_dataset(job_id)

    db.expire_all()
    kept = db.query(GenerationRecord).filter_by(job_id=job_id).one()
    stale = db.get(GenerationJob, job_id)
    assert (stale.status, stale.progress_done, stale.progress_total) == (
        "running",
        1,
        2,
    )
    stale.heartbeat_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()

    second_calls = []

    def second_attempt(text, count, config, language=None):
        second_calls.append(text)
        return [
            generation.QAItem(question="kept?", answer="dup", context=""),
            generation.QAItem(question="New?", answer="A.", context=""),
        ]

    monkeypatch.setattr(generation, "generate_qa", second_attempt)
    tasks.recover_stale_generation_jobs()

    db.expire_all()
    saved = db.get(GenerationJob, job_id)
    records = (
        db.query(GenerationRecord)
        .filter_by(job_id=job_id)
        .order_by(GenerationRecord.record_index)
        .all()
    )
    assert (saved.status, saved.attempt) == ("completed", 2)
    # Only the unfinished unit was requested again.
    assert second_calls == first_calls[1:]
    assert [(r.id, r.question, r.record_index) for r in records] == [
        (kept.id, "Kept?", 0),
        (records[1].id, "New?", 1),
    ]
    assert saved.generated_count == 2
    assert saved.progress_done == 2


def test_recover_pending_job_whose_message_was_lost(db, object_store, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from app import tasks
    from app.models import GenerationJob, OutboxEvent

    workspace, document, job = _setup(db, object_store)
    job.created_at = datetime.now(timezone.utc) - timedelta(hours=1)
    db.commit()
    dispatched = []
    monkeypatch.setattr(tasks, "dispatch_outbox_event", dispatched.append)

    tasks.recover_stale_generation_jobs()

    db.expire_all()
    event = db.query(OutboxEvent).filter_by(dedupe_key=f"generation:{job.id}").one()
    assert event.payload == {"job_id": job.id}
    assert dispatched == [event.id]
    assert db.get(GenerationJob, job.id).status == "pending"


def test_slow_generation_call_keeps_its_lease(db, object_store, monkeypatch):
    import time

    from app import generation, tasks
    from app.config import settings
    from app.db import SessionLocal
    from app.models import GenerationJob

    workspace, document, job = _setup(db, object_store, mode="document", requested=1)
    monkeypatch.setattr(settings, "generation_lease_seconds", 0.03)
    beats = []

    def slow_generate(text, count, config, language=None):
        # Stay "in the provider call" until the lease is refreshed.
        with SessionLocal() as check:
            started = check.get(GenerationJob, job.id).heartbeat_at
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                check.expire_all()
                if check.get(GenerationJob, job.id).heartbeat_at > started:
                    beats.append(True)
                    break
                time.sleep(0.01)
        return [generation.QAItem(question="Q?", answer="A.", context="ctx")]

    monkeypatch.setattr(generation, "generate_qa", slow_generate)
    tasks.generate_dataset(job.id)

    assert beats == [True]
    db.expire_all()
    assert db.get(GenerationJob, job.id).status == "completed"


def test_resume_refuses_changed_units_with_the_same_count(
    db, object_store, monkeypatch
):
    import pytest

    from app import generation, tasks
    from app.models import GenerationJob

    workspace, document, job = _setup(db, object_store)
    job_id = job.id
    calls = []

    def first_attempt(text, count, config, language=None):
        calls.append(text)
        if len(calls) == 2:
            raise SystemExit("worker stopped")
        return [generation.QAItem(question="Kept?", answer="A.", context="")]

    monkeypatch.setattr(generation, "generate_qa", first_attempt)
    with pytest.raises(SystemExit):
        tasks.generate_dataset(job_id)

    # Same length, so the same number of units, but different text.
    key = text_storage_key(workspace.id, document.id)
    object_store[key] = DOC_TEXT.replace("EvalHub", "EvalBus").encode()
    db.expire_all()
    stale = db.get(GenerationJob, job_id)
    stale.status = "pending"
    db.commit()

    monkeypatch.setattr(
        generation, "generate_qa", lambda *args, **kwargs: pytest.fail("resumed")
    )
    tasks.generate_dataset(job_id)

    db.expire_all()
    saved = db.get(GenerationJob, job_id)
    assert saved.status == "failed"
    assert "units changed" in saved.error
