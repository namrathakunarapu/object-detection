"""
main.py
-------
Command-line entry point.

Usage:
    python main.py --video office_recording.mp4
    python main.py --video /path/to/folder_of_videos --batch
"""

import argparse
import glob
import os

from detector import UnwantedObjectDetector


def main():
    parser = argparse.ArgumentParser(description="Detect unwanted objects in recorded office video.")
    parser.add_argument("--video", type=str, default=None, help="Path to a video file or a folder of videos.")
    parser.add_argument("--batch", action="store_true", help="Treat --video as a folder and process every video in it.")
    args = parser.parse_args()

    detector = UnwantedObjectDetector()

    if args.batch and args.video:
        video_files = sorted(
            glob.glob(os.path.join(args.video, "*.mp4"))
            + glob.glob(os.path.join(args.video, "*.avi"))
            + glob.glob(os.path.join(args.video, "*.mov"))
        )
        if not video_files:
            print(f"No video files found in {args.video}")
            return
        for vf in video_files:
            detector.process_video(vf)
    else:
        detector.process_video(args.video)


if __name__ == "__main__":
    main()
