from __future__ import annotations

from typing import Iterable, Sequence


Point = tuple[float, float]


def euclidean_distance(point_a: Point, point_b: Point) -> float:
    dx = point_a[0] - point_b[0]
    dy = point_a[1] - point_b[1]
    return (dx * dx + dy * dy) ** 0.5


def _validate_points(points: Sequence[Point], expected_count: int, name: str) -> None:
    if len(points) != expected_count:
        raise ValueError(f"{name} harus berisi {expected_count} titik, diterima {len(points)}.")


def eye_aspect_ratio(eye_points: Sequence[Point]) -> float:
    _validate_points(eye_points, expected_count=6, name="eye_points")
    vertical_1 = euclidean_distance(eye_points[1], eye_points[5])
    vertical_2 = euclidean_distance(eye_points[2], eye_points[4])
    horizontal = euclidean_distance(eye_points[0], eye_points[3])
    if horizontal == 0:
        return 0.0
    return (vertical_1 + vertical_2) / (2.0 * horizontal)


def mouth_aspect_ratio(mouth_points: Sequence[Point]) -> float:
    _validate_points(mouth_points, expected_count=4, name="mouth_points")
    horizontal = euclidean_distance(mouth_points[0], mouth_points[1])
    vertical = euclidean_distance(mouth_points[2], mouth_points[3])
    if horizontal == 0:
        return 0.0
    return vertical / horizontal


def rolling_average(values: Iterable[float]) -> float:
    values = list(values)
    if not values:
        return 0.0
    return sum(values) / len(values)
