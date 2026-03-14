from __future__ import annotations

import unittest

from deteksi_kantuk.metrics import eye_aspect_ratio, euclidean_distance, mouth_aspect_ratio


class MetricsTestCase(unittest.TestCase):
    def test_euclidean_distance(self) -> None:
        self.assertAlmostEqual(euclidean_distance((0.0, 0.0), (3.0, 4.0)), 5.0)

    def test_eye_aspect_ratio_returns_expected_value(self) -> None:
        eye_points = [
            (0.0, 0.0),
            (1.0, 2.0),
            (2.0, 2.0),
            (4.0, 0.0),
            (2.0, -2.0),
            (1.0, -2.0),
        ]
        self.assertAlmostEqual(eye_aspect_ratio(eye_points), 1.0)

    def test_mouth_aspect_ratio_returns_expected_value(self) -> None:
        mouth_points = [
            (0.0, 0.0),
            (4.0, 0.0),
            (2.0, 2.0),
            (2.0, -2.0),
        ]
        self.assertAlmostEqual(mouth_aspect_ratio(mouth_points), 1.0)


if __name__ == "__main__":
    unittest.main()
