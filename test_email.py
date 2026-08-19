"""
test_email.py
--------------
Sends ONE test email using your configured Gmail credentials, without
running the full video/YOLO pipeline. Use this first to confirm your
SENDER_EMAIL / SENDER_APP_PASSWORD / RECEIVER_EMAILS are correct before
testing the whole thing end-to-end.

Usage:
    export SENDER_EMAIL="you@gmail.com"
    export SENDER_APP_PASSWORD="xxxx xxxx xxxx xxxx"
    export RECEIVER_EMAILS="teammate1@company.com,teammate2@company.com"
    python test_email.py
"""

import os
import sys
from datetime import datetime

import cv2
import numpy as np

import config
import email_notifier


def make_dummy_screenshot(path: str):
    """Create a placeholder image so the email has a real attachment to send."""
    img = np.zeros((300, 500, 3), dtype=np.uint8)
    img[:] = (40, 40, 40)
    cv2.rectangle(img, (30, 30), (470, 270), (0, 0, 255), 3)
    cv2.putText(img, "TEST DETECTION", (60, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(img, "email_notifier.py smoke test", (60, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, img)


def main():
    if not config.SENDER_EMAIL or not config.SENDER_APP_PASSWORD:
        print("SENDER_EMAIL / SENDER_APP_PASSWORD are not set. Export them first, e.g.:")
        print('  export SENDER_EMAIL="you@gmail.com"')
        print('  export SENDER_APP_PASSWORD="xxxx xxxx xxxx xxxx"')
        print('  export RECEIVER_EMAILS="teammate@company.com"')
        sys.exit(1)

    if not config.RECEIVER_EMAILS:
        print("RECEIVER_EMAILS is not set. Export it first, e.g.:")
        print('  export RECEIVER_EMAILS="teammate1@company.com,teammate2@company.com"')
        sys.exit(1)

    screenshot_path = os.path.join(config.SCREENSHOT_DIR, "test_screenshot.jpg")
    make_dummy_screenshot(screenshot_path)

    print(f"Sending test email to: {', '.join(config.RECEIVER_EMAILS)} ...")
    success = email_notifier.send_notification(
        object_name="test object",
        confidence=0.99,
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        screenshot_path=screenshot_path,
    )

    if success:
        print("Success — check the recipient inbox (and spam folder).")
    else:
        print("Failed — check the logged error above (common cause: using your normal "
              "Gmail password instead of an App Password).")
        sys.exit(1)


if __name__ == "__main__":
    main()
