from pathlib import Path
from app.config.settings import get_settings


def verify_model_file(model_path: str | None = None) -> tuple[bool, Path]:
    """Verify that the configured YOLO model file exists on disk.

    Does not silently substitute a different model if the configured file is missing.
    """
    settings = get_settings()
    target = Path(model_path or settings.yolo_model_path)
    return target.is_file(), target
