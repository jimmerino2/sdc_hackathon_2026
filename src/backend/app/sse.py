import json
import queue
import threading
from collections.abc import Callable

from fastapi.responses import StreamingResponse

KEEPALIVE_SECONDS = 10  # a quiet connection (the model may think for a while) is not closed by proxies in between


def event_stream(work: Callable[[Callable[[dict], None]], None]) -> StreamingResponse:
    """Run work(emit) in a thread and send each dict it emits as a server-sent event, with keepalives while it is quiet.
    work should catch its own errors and emit a final event for them; the stream ends when work returns."""
    events: queue.Queue = queue.Queue()
    done = object()

    def run():
        try:
            work(events.put)
        finally:
            events.put(done)  # never leave the stream hanging

    def stream():
        threading.Thread(target=run, daemon=True).start()
        while True:
            try:
                item = events.get(timeout=KEEPALIVE_SECONDS)
            except queue.Empty:
                yield ": keepalive\n\n"
                continue
            if item is done:
                return
            yield f"data: {json.dumps(item)}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
