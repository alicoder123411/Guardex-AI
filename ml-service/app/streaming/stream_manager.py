from app.streaming.frame_reader import FrameReader


class StreamManager:
    """Manages active RTSP stream readers and camera disconnection recovery."""

    def __init__(self) -> None:
        self._readers: dict[str, FrameReader] = {}

    def register(self, session_id: str, rtsp_url: str) -> FrameReader:
        """Create and register a FrameReader for a live session."""
        reader = FrameReader(rtsp_url)
        self._readers[session_id] = reader
        return reader

    def release(self, session_id: str) -> None:
        """Release and remove the FrameReader for a session."""
        reader = self._readers.pop(session_id, None)
        if reader is not None:
            reader.release()
