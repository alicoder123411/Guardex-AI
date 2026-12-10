import logging
import threading
import time
from typing import Any, Optional
import httpx
from app.config.settings import get_settings
from app.pipeline.frame_processor import FrameProcessor
from app.streaming.stream_manager import StreamManager

logger = logging.getLogger(__name__)


class LivePipeline:
    """Runs the shared FrameProcessor on continuous RTSP camera frames."""

    def __init__(self) -> None:
        self.stream_manager = StreamManager()
        self.active_sessions: dict[str, str] = {}
        self._stop_events: dict[str, threading.Event] = {}
        self._threads: dict[str, threading.Thread] = {}

    def _post_metrics(self, payload: dict[str, Any]) -> None:
        settings = get_settings()
        url = f"{settings.backend_url.rstrip('/')}/api/monitoring/metrics"
        try:
            with httpx.Client(trust_env=False, timeout=5.0) as client:
                client.post(url, json=payload)
        except Exception as exc:
            logger.debug("Failed to post live metrics: %s", exc)

    def _run_loop(
        self,
        session_id: str,
        rtsp_url: str,
        stop_event: threading.Event,
        config: Optional[dict[str, Any]] = None,
    ) -> None:
        logger.info("Live worker started for sessionId=%s", session_id)
        processor = FrameProcessor(options=config or {})
        reader = self.stream_manager.register(session_id, rtsp_url)

        frame_index = 0
        start_time = time.monotonic()
        last_emit = 0.0

        try:
            while not stop_event.is_set():
                if not reader.open():
                    logger.warning("Unable to open RTSP stream for sessionId=%s; retrying in 3s...", session_id)
                    if stop_event.wait(3.0):
                        break
                    continue

                while not stop_event.is_set():
                    ok, frame = reader.read()
                    if not ok or frame is None:
                        logger.warning("Lost RTSP frame for sessionId=%s; reconnecting...", session_id)
                        reader.release()
                        if stop_event.wait(2.0):
                            break
                        break

                    now = time.monotonic()
                    res = processor.process_frame(frame, now - start_time, frame_index)
                    frame_index += 1

                    # Throttle live Socket.IO updates to ~4 Hz
                    if now - last_emit >= 0.25:
                        last_emit = now
                        self._post_metrics(
                            {
                                "sessionId": session_id,
                                "totalObjects": res["totalObjects"],
                                "averageObjectSpeed": res["averageObjectSpeedMps"],
                                "beltSpeed": res["beltSpeedMps"],
                                "beltStatus": res["beltStatus"],
                                "trackedObjects": [
                                    {
                                        "trackId": obj["trackId"],
                                        "label": obj["label"],
                                        "speed": obj["speedMps"],
                                        "counted": obj["counted"],
                                    }
                                    for obj in res["trackedObjects"]
                                ],
                            }
                        )
        except Exception as exc:
            logger.exception("Live pipeline error for sessionId=%s: %s", session_id, exc)
        finally:
            self.stream_manager.release(session_id)
            self.active_sessions.pop(session_id, None)
            logger.info("Live worker stopped for sessionId=%s", session_id)

    def start(self, session_id: str, rtsp_url: str, config: Optional[dict[str, Any]] = None) -> None:
        """Register and start a live RTSP monitoring session in a background thread."""
        if session_id in self._threads and self._threads[session_id].is_alive():
            return
        stop_event = threading.Event()
        self._stop_events[session_id] = stop_event
        self.active_sessions[session_id] = rtsp_url
        thread = threading.Thread(
            target=self._run_loop,
            args=(session_id, rtsp_url, stop_event, config),
            daemon=True,
        )
        self._threads[session_id] = thread
        thread.start()

    def stop(self, session_id: str | None = None) -> None:
        """Stop an active live monitoring session and release camera resources."""
        targets = [session_id] if session_id else list(self._stop_events.keys())
        for sid in targets:
            ev = self._stop_events.pop(sid, None)
            if ev is not None:
                ev.set()
            self.active_sessions.pop(sid, None)
            self.stream_manager.release(sid)
        logger.info("Stopped live pipeline for sessionId=%s", session_id)
