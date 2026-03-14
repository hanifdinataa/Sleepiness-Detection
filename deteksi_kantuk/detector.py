from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time

import cv2
import mediapipe as mp

from deteksi_kantuk.alerts import AlarmPlayer
from deteksi_kantuk.config import DetectorConfig
from deteksi_kantuk.landmarks import (
    LEFT_EYE_INDICES,
    MOUTH_INDICES,
    RIGHT_EYE_INDICES,
    landmarks_to_points,
)
from deteksi_kantuk.logger import EventLogger, LogRecord
from deteksi_kantuk.metrics import eye_aspect_ratio, mouth_aspect_ratio
from deteksi_kantuk.overlay import OverlayState, draw_footer, draw_points, draw_status_panel


@dataclass(slots=True)
class DetectionState:
    status: str = "TIDAK TERDETEKSI"
    message: str = "Menunggu wajah terdeteksi"
    ear: float = 0.0
    mar: float = 0.0
    face_detected: bool = False
    consecutive_closed_frames: int = 0
    consecutive_yawn_frames: int = 0
    no_face_frames: int = 0
    total_alerts: int = 0
    eye_alert_active: bool = False
    yawn_alert_active: bool = False


class DriverDrowsinessDetector:
    def __init__(
        self,
        config: DetectorConfig,
        camera_index: int = 0,
        frame_width: int = 1280,
        frame_height: int = 720,
        save_video_path: str | None = None,
    ) -> None:
        self.config = config
        self.camera_index = camera_index
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.save_video_path = save_video_path
        self.state = DetectionState()
        self.alarm = AlarmPlayer(cooldown_seconds=config.alarm_cooldown_seconds)
        self.logger = EventLogger(config.log_dir)
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=config.max_num_faces,
            refine_landmarks=True,
            min_detection_confidence=config.detection_confidence,
            min_tracking_confidence=config.tracking_confidence,
        )

    def run(self) -> None:
        capture = cv2.VideoCapture(self.camera_index)
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)

        if not capture.isOpened():
            self.logger.close()
            raise RuntimeError("Kamera tidak dapat dibuka. Periksa koneksi kamera Anda.")

        writer = self._create_writer_if_needed(capture)
        prev_time = time.perf_counter()

        try:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break

                frame = cv2.flip(frame, 1)
                frame = self._process_frame(frame)

                current_time = time.perf_counter()
                fps = 1.0 / max(current_time - prev_time, 1e-6)
                prev_time = current_time

                overlay_state = OverlayState(
                    status=self.state.status,
                    message=self.state.message,
                    ear=self.state.ear,
                    mar=self.state.mar,
                    left_eye_closed_frames=self.state.consecutive_closed_frames,
                    yawn_frames=self.state.consecutive_yawn_frames,
                    face_detected=self.state.face_detected,
                    alert_count=self.state.total_alerts,
                )
                draw_status_panel(frame, overlay_state, fps)
                draw_footer(frame)

                if writer is not None:
                    writer.write(frame)

                cv2.imshow(self.config.window_name, frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
        finally:
            capture.release()
            if writer is not None:
                writer.release()
            self.face_mesh.close()
            self.logger.close()
            cv2.destroyAllWindows()

    def _process_frame(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
            self._handle_no_face()
            return frame

        face_landmarks = results.multi_face_landmarks[0]
        frame_height, frame_width = frame.shape[:2]

        left_eye_points = landmarks_to_points(
            face_landmarks, LEFT_EYE_INDICES, frame_width, frame_height
        )
        right_eye_points = landmarks_to_points(
            face_landmarks, RIGHT_EYE_INDICES, frame_width, frame_height
        )
        mouth_points = landmarks_to_points(
            face_landmarks, MOUTH_INDICES, frame_width, frame_height
        )

        left_ear = eye_aspect_ratio(left_eye_points)
        right_ear = eye_aspect_ratio(right_eye_points)
        ear = (left_ear + right_ear) / 2.0
        mar = mouth_aspect_ratio(mouth_points)

        self.state.face_detected = True
        self.state.no_face_frames = 0
        self.state.ear = ear
        self.state.mar = mar

        eyes_closed = ear < self.config.ear_threshold
        yawning = mar > self.config.mar_threshold

        self.state.consecutive_closed_frames = (
            self.state.consecutive_closed_frames + 1 if eyes_closed else 0
        )
        self.state.consecutive_yawn_frames = (
            self.state.consecutive_yawn_frames + 1 if yawning else 0
        )

        if self.config.show_mesh:
            draw_points(frame, left_eye_points + right_eye_points, (255, 255, 0))
            draw_points(frame, mouth_points, (255, 0, 255))

        self._update_status()
        return frame

    def _update_status(self) -> None:
        if self.state.consecutive_closed_frames >= self.config.consecutive_eye_frames:
            self.state.status = "BAHAYA"
            self.state.message = "Mata tertutup terlalu lama"
            if not self.state.eye_alert_active:
                self._trigger_event(
                    event_type="eye_closure",
                    detail="Alarm aktif karena mata tertutup berturut-turut.",
                    play_alarm=True,
                )
                self.state.eye_alert_active = True
            return

        self.state.eye_alert_active = False

        if self.state.consecutive_yawn_frames >= self.config.consecutive_yawn_frames:
            self.state.status = "WASPADA"
            self.state.message = "Pengemudi terdeteksi menguap"
            if not self.state.yawn_alert_active:
                self._trigger_event(
                    event_type="yawn",
                    detail="Terdeteksi menguap dalam beberapa frame beruntun.",
                    play_alarm=False,
                )
                self.state.yawn_alert_active = True
            return

        self.state.yawn_alert_active = False

        if self.state.consecutive_closed_frames > 0:
            self.state.status = "SIAGA"
            self.state.message = "Mata mulai tertutup"
            return

        if self.state.consecutive_yawn_frames > 0:
            self.state.status = "SIAGA"
            self.state.message = "Mulut terbuka, verifikasi menguap"
            return

        self.state.status = "AMAN"
        self.state.message = "Pengemudi terpantau fokus"

    def _handle_no_face(self) -> None:
        self.state.face_detected = False
        self.state.ear = 0.0
        self.state.mar = 0.0
        self.state.consecutive_closed_frames = 0
        self.state.consecutive_yawn_frames = 0
        self.state.eye_alert_active = False
        self.state.yawn_alert_active = False
        self.state.no_face_frames += 1

        if self.state.no_face_frames >= self.config.no_face_warning_frames:
            self.state.status = "TIDAK TERDETEKSI"
            self.state.message = "Wajah tidak terdeteksi, posisikan wajah ke kamera"
            return

        self.state.status = "TIDAK TERDETEKSI"
        self.state.message = "Mencari wajah..."

    def _trigger_event(self, event_type: str, detail: str, play_alarm: bool) -> None:
        if play_alarm and self.alarm.trigger():
            detail = f"{detail} Suara alarm diputar."
        self.state.total_alerts += 1
        self.logger.log(
            LogRecord(
                event_type=event_type,
                status=self.state.status,
                ear=self.state.ear,
                mar=self.state.mar,
                detail=detail,
            )
        )

    def _create_writer_if_needed(self, capture) -> cv2.VideoWriter | None:
        if not self.save_video_path:
            return None

        output_path = Path(self.save_video_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fps = capture.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 20.0
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        return cv2.VideoWriter(
            str(output_path),
            fourcc,
            fps,
            (self.frame_width, self.frame_height),
        )
