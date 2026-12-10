import logging
import shutil
import subprocess
from pathlib import Path
import cv2
import httpx
from app.config.settings import get_settings
from app.pipeline.frame_processor import FrameProcessor
from app.schemas.video_schema import ProcessVideoRequest

logger = logging.getLogger(__name__)


def _transcode_to_h264(raw_path: Path, final_path: Path) -> None:
    """Transcode OpenCV mp4v output to browser-playable H.264 MP4 using FFmpeg."""
    ffmpeg_exe = shutil.which("ffmpeg")
    if not ffmpeg_exe:
        try:
            import imageio_ffmpeg

            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            ffmpeg_exe = None

    if not ffmpeg_exe:
        raw_path.replace(final_path)
        return

    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(raw_path),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(final_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode == 0 and final_path.exists():
        raw_path.unlink(missing_ok=True)
    else:
        logger.warning("FFmpeg H.264 transcode failed (%s); falling back to raw mp4v.", proc.stderr)
        raw_path.replace(final_path)


class VideoPipeline:
    """Runs the shared FrameProcessor on recorded video files and writes annotated output."""

    def _post_callback(self, endpoint: str, payload: dict) -> None:
        settings = get_settings()
        url = f"{settings.backend_url.rstrip('/')}{endpoint}"
        try:
            with httpx.Client(trust_env=False, timeout=10.0) as client:
                client.post(url, json=payload)
        except Exception as exc:
            logger.warning("Failed to send callback to %s: %s", url, exc)

    def run(self, request: ProcessVideoRequest) -> None:
        """Background task entry point for processing an uploaded video."""
        logger.info("Starting video processing for videoId=%s", request.videoId)
        cap = None
        writer = None

        try:
            cap = cv2.VideoCapture(request.inputPath)
            if not cap.isOpened():
                raise RuntimeError(f"Unable to open input video: {request.inputPath}")

            fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

            output_path = Path(request.outputPath)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            raw_output_path = output_path.with_name(f"raw_{output_path.name}")
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            writer = cv2.VideoWriter(str(raw_output_path), fourcc, fps, (width, height))
            if not writer.isOpened():
                raise RuntimeError(f"Unable to open VideoWriter for: {raw_output_path}")

            processor = FrameProcessor(options=request.options)

            frame_index = 0
            last_reported_pct = -1
            belt_speed_samples: list[float] = []
            latest_result: dict = {
                "totalObjects": 0,
                "averageObjectSpeedMps": None,
                "beltSpeedMps": None,
            }

            while True:
                ok, frame = cap.read()
                if not ok:
                    break

                timestamp = frame_index / fps
                result = processor.process_frame(frame, timestamp, frame_index)
                writer.write(result["annotatedFrame"])

                if result["beltSpeedMps"] is not None:
                    belt_speed_samples.append(result["beltSpeedMps"])
                latest_result = result

                frame_index += 1
                if total_frames > 0:
                    pct = min(99, int((frame_index * 100) / total_frames))
                    if pct >= last_reported_pct + 5:
                        last_reported_pct = pct
                        self._post_callback(
                            f"/api/videos/{request.videoId}/progress",
                            {
                                "videoId": request.videoId,
                                "sessionId": request.sessionId,
                                "progress": pct,
                                "totalObjects": result["totalObjects"],
                                "averageObjectSpeed": result["averageObjectSpeedMps"],
                                "beltSpeed": result["beltSpeedMps"],
                                "trackedObjects": result["trackedObjects"],
                            },
                        )

            duration = (frame_index / fps) if fps > 0 else 0.0
            writer.release()
            writer = None
            _transcode_to_h264(raw_output_path, output_path)
            all_obj_speeds = list(processor.object_speeds.values())
            avg_obj_speed = sum(all_obj_speeds) / len(all_obj_speeds) if all_obj_speeds else None
            avg_belt_speed = sum(belt_speed_samples) / len(belt_speed_samples) if belt_speed_samples else None

            detections_summary = [
                {
                    "trackId": tid,
                    "objectSpeed": round(spd, 3),
                    "counted": tid in processor.counting_manager.counter.counted_track_ids,
                }
                for tid, spd in processor.object_speeds.items()
            ] if processor.counting_manager else []

            self._post_callback(
                f"/api/videos/{request.videoId}/complete",
                {
                    "videoId": request.videoId,
                    "sessionId": request.sessionId,
                    "processedPath": str(output_path),
                    "duration": round(duration, 2),
                    "totalObjects": latest_result["totalObjects"],
                    "averageObjectSpeed": round(avg_obj_speed, 3) if avg_obj_speed is not None else None,
                    "averageBeltSpeed": round(avg_belt_speed, 3) if avg_belt_speed is not None else None,
                    "detections": detections_summary,
                },
            )
            logger.info("Completed video processing for videoId=%s", request.videoId)

        except Exception as exc:
            logger.exception("Video processing failed for videoId=%s: %s", request.videoId, exc)
            self._post_callback(
                f"/api/videos/{request.videoId}/fail",
                {
                    "videoId": request.videoId,
                    "sessionId": request.sessionId,
                    "error": str(exc),
                },
            )
        finally:
            if cap is not None:
                cap.release()
            if writer is not None:
                writer.release()
