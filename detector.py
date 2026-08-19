"""
detector.py
-----------
Implements the pipeline:

    Recorded office video
        -> OpenCV reads video frame-by-frame
        -> YOLO detects objects
        -> Check whether detected object is unwanted
        -> If unwanted object -> capture screenshot
        -> Generate notification (object + confidence + timestamp + screenshot)
        -> Send notification via email
"""

import logging
import os
import time
from datetime import datetime, timedelta

import cv2
from ultralytics import YOLO

import config
import email_notifier

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class UnwantedObjectDetector:
    def __init__(self):
        os.makedirs(config.SCREENSHOT_DIR, exist_ok=True)
        logger.info("Loading YOLO model: %s", config.MODEL_PATH)
        self.model = YOLO(config.MODEL_PATH)
        # Tracks the last time each object class triggered a notification,
        # so we don't spam the team every single frame it stays in view.
        self._last_notified = {}

    def _is_unwanted(self, class_name: str) -> bool:
        return class_name.lower() in config.UNWANTED_OBJECTS

    def _cooldown_elapsed(self, class_name: str) -> bool:
        last = self._last_notified.get(class_name)
        if last is None:
            return True
        return datetime.now() - last >= timedelta(seconds=config.NOTIFICATION_COOLDOWN_SECONDS)

    def _save_screenshot(self, frame, class_name: str, confidence: float, box, frame_number: int) -> str:
        """Draw the bounding box + label on a copy of the frame and save it."""
        annotated = frame.copy()
        x1, y1, x2, y2 = map(int, box)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
        label = f"{class_name} {confidence:.0%}"
        cv2.putText(
            annotated, label, (x1, max(y1 - 10, 0)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2,
        )

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = class_name.replace(" ", "_")
        filename = f"{safe_name}_frame{frame_number}_{ts}.jpg"
        path = os.path.join(config.SCREENSHOT_DIR, filename)
        cv2.imwrite(path, annotated)
        return path

    def process_video(self, video_source: str = None):
        video_source = video_source or config.VIDEO_SOURCE
        cap = cv2.VideoCapture(video_source)

        if not cap.isOpened():
            logger.error("Could not open video source: %s", video_source)
            return

        logger.info("Processing video: %s", video_source)
        frame_number = 0
        detections_found = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break  # end of video

            frame_number += 1
            if frame_number % config.FRAME_SKIP != 0:
                continue  # skip frames for speed

            results = self.model.predict(frame, conf=config.CONFIDENCE_THRESHOLD, verbose=False)

            for result in results:
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    class_name = self.model.names[class_id]
                    confidence = float(box.conf[0])

                    if not self._is_unwanted(class_name):
                        continue

                    detections_found += 1
                    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    logger.warning(
                        "Unwanted object detected: %s (%.2f%%) at frame %d",
                        class_name, confidence * 100, frame_number,
                    )

                    xyxy = box.xyxy[0].tolist()
                    screenshot_path = self._save_screenshot(
                        frame, class_name, confidence, xyxy, frame_number
                    )

                    if self._cooldown_elapsed(class_name):
                        email_notifier.send_notification(
                            object_name=class_name,
                            confidence=confidence,
                            timestamp=timestamp_str,
                            screenshot_path=screenshot_path,
                        )
                        self._last_notified[class_name] = datetime.now()
                    else:
                        logger.info(
                            "Cooldown active for '%s' — screenshot saved but email skipped.",
                            class_name,
                        )

        cap.release()
        logger.info(
            "Finished processing %s. Frames scanned: %d. Unwanted detections: %d.",
            video_source, frame_number, detections_found,
        )


if __name__ == "__main__":
    start = time.time()
    detector = UnwantedObjectDetector()
    detector.process_video()
    logger.info("Total run time: %.1fs", time.time() - start)
