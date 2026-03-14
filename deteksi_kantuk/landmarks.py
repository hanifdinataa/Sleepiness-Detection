from __future__ import annotations

from typing import Sequence


LEFT_EYE_INDICES: tuple[int, ...] = (362, 385, 387, 263, 373, 380)
RIGHT_EYE_INDICES: tuple[int, ...] = (33, 160, 158, 133, 153, 144)
MOUTH_INDICES: tuple[int, ...] = (78, 308, 13, 14)


def landmarks_to_points(
    face_landmarks: object,
    indices: Sequence[int],
    frame_width: int,
    frame_height: int,
) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for index in indices:
        landmark = face_landmarks.landmark[index]
        x = landmark.x * frame_width
        y = landmark.y * frame_height
        points.append((x, y))
    return points
