from __future__ import annotations

from dataclasses import dataclass

import cv2


@dataclass(slots=True)
class OverlayState:
    status: str
    message: str
    ear: float
    mar: float
    left_eye_closed_frames: int
    yawn_frames: int
    face_detected: bool
    alert_count: int


def draw_status_panel(frame, state: OverlayState, fps: float) -> None:
    color = _status_color(state.status)
    cv2.rectangle(frame, (20, 20), (470, 210), (18, 18, 18), -1)
    cv2.rectangle(frame, (20, 20), (470, 210), color, 2)

    cv2.putText(frame, "AI Deteksi Kantuk Pengemudi", (35, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
    cv2.putText(frame, f"Status  : {state.status}", (35, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
    cv2.putText(frame, f"Pesan   : {state.message}", (35, 112), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (235, 235, 235), 1)
    cv2.putText(frame, f"EAR     : {state.ear:.3f}", (35, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, f"MAR     : {state.mar:.3f}", (35, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, f"FPS     : {fps:.1f}", (255, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, f"Alert   : {state.alert_count}", (255, 165), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    face_label = "Terdeteksi" if state.face_detected else "Tidak ada"
    cv2.putText(frame, f"Wajah   : {face_label}", (35, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def draw_points(frame, points: list[tuple[float, float]], color: tuple[int, int, int]) -> None:
    for x, y in points:
        cv2.circle(frame, (int(x), int(y)), 2, color, -1)


def draw_footer(frame) -> None:
    message = "Tekan Q untuk keluar"
    cv2.putText(
        frame,
        message,
        (20, frame.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
    )


def _status_color(status: str) -> tuple[int, int, int]:
    mapping = {
        "AMAN": (60, 200, 90),
        "SIAGA": (0, 220, 255),
        "WASPADA": (0, 165, 255),
        "BAHAYA": (0, 0, 255),
        "TIDAK TERDETEKSI": (180, 180, 180),
    }
    return mapping.get(status, (255, 255, 255))
