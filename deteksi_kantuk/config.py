from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class DetectorConfig:
    ear_threshold: float = 0.23
    mar_threshold: float = 0.60
    consecutive_eye_frames: int = 18
    consecutive_yawn_frames: int = 15
    detection_confidence: float = 0.5
    tracking_confidence: float = 0.5
    max_num_faces: int = 1
    show_mesh: bool = False
    no_face_warning_frames: int = 30
    alarm_cooldown_seconds: float = 2.0
    window_name: str = "AI Deteksi Kantuk Pengemudi"
    log_dir: str = "logs"
