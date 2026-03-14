from __future__ import annotations

import argparse

from deteksi_kantuk.config import DetectorConfig
from deteksi_kantuk.detector import DriverDrowsinessDetector


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI Deteksi Kantuk Pengemudi berbasis webcam."
    )
    parser.add_argument("--camera-index", type=int, default=0, help="Index kamera.")
    parser.add_argument("--width", type=int, default=1280, help="Lebar frame kamera.")
    parser.add_argument("--height", type=int, default=720, help="Tinggi frame kamera.")
    parser.add_argument(
        "--show-mesh",
        action="store_true",
        help="Tampilkan titik face mesh untuk debugging.",
    )
    parser.add_argument(
        "--save-video",
        type=str,
        default="",
        help="Simpan hasil video ke path output, misalnya output/result.mp4.",
    )
    parser.add_argument(
        "--ear-threshold",
        type=float,
        default=0.23,
        help="Threshold Eye Aspect Ratio untuk mendeteksi mata tertutup.",
    )
    parser.add_argument(
        "--mar-threshold",
        type=float,
        default=0.60,
        help="Threshold Mouth Aspect Ratio untuk mendeteksi menguap.",
    )
    parser.add_argument(
        "--eye-frames",
        type=int,
        default=18,
        help="Jumlah frame berturut-turut mata tertutup sebelum alarm aktif.",
    )
    parser.add_argument(
        "--yawn-frames",
        type=int,
        default=15,
        help="Jumlah frame berturut-turut mulut terbuka sebelum status menguap aktif.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = DetectorConfig(
        ear_threshold=args.ear_threshold,
        mar_threshold=args.mar_threshold,
        consecutive_eye_frames=args.eye_frames,
        consecutive_yawn_frames=args.yawn_frames,
        show_mesh=args.show_mesh,
    )
    detector = DriverDrowsinessDetector(
        config=config,
        camera_index=args.camera_index,
        frame_width=args.width,
        frame_height=args.height,
        save_video_path=args.save_video or None,
    )
    detector.run()


if __name__ == "__main__":
    main()
