"""In-memory event store used by the demo SSE endpoint.

Production note: replace with Redis Stream. This class exists only to make the
replay/ack protocol testable locally without external infrastructure.
"""

from collections import defaultdict
from threading import Lock
from typing import Dict, List, Optional


class EventStore:
    def __init__(self, max_events: int = 200) -> None:
        self._lock = Lock()
        self._max = max_events
        self._counters: Dict[str, int] = defaultdict(int)
        self._streams: Dict[str, List[dict]] = defaultdict(list)

    def append(self, stream_id: str, event: str, data: str) -> dict:
        with self._lock:
            self._counters[stream_id] += 1
            record = {
                "id": str(self._counters[stream_id]),
                "event": event,
                "data": data,
            }
            items = self._streams[stream_id]
            items.append(record)
            if len(items) > self._max:
                del items[: len(items) - self._max]
            return record

    def since(self, stream_id: str, last_event_id: Optional[str]) -> List[dict]:
        with self._lock:
            items = list(self._streams.get(stream_id, []))
        if not last_event_id:
            return items
        try:
            cursor = int(last_event_id)
        except (TypeError, ValueError):
            return items
        return [record for record in items if int(record["id"]) > cursor]
