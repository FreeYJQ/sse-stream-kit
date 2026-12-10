from fastapi.testclient import TestClient

from src.app import app, store

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_publish_then_replay():
    stream = "test-replay"
    created = client.post(
        "/events/publish",
        json={"stream_id": stream, "event": "message", "data": {"text": "hi"}},
    )
    assert created.status_code == 200
    first_id = created.json()["id"]

    replay = client.get(
        "/events/replay", params={"stream_id": stream}
    ).json()["events"]
    assert replay[-1]["id"] == first_id

    after = client.get(
        "/events/replay",
        params={"stream_id": stream, "last_event_id": first_id},
    ).json()["events"]
    assert after == []


def test_event_store_keeps_monotonic_ids_after_trim():
    store._max = 2
    first = store.append("trim-test", "message", '{"n":1}')
    second = store.append("trim-test", "message", '{"n":2}')
    third = store.append("trim-test", "message", '{"n":3}')
    assert int(first["id"]) < int(second["id"]) < int(third["id"])
    assert len(store.since("trim-test", None)) == 2
