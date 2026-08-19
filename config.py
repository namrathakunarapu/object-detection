"""
config.py
---------
All tunable settings for the unwanted-object detection pipeline live here.
Keep secrets (email password) out of source control by reading them from
environment variables instead of hardcoding them.
"""

import os

# ---------------------------------------------------------------------------
# VIDEO INPUT
# ---------------------------------------------------------------------------
# Path to the recorded office video. Can also be a folder of videos, or 0
# for a live webcam feed (kept here for flexibility, though the requirement
# is recorded video).
VIDEO_SOURCE = os.environ.get("VIDEO_SOURCE", "office_recording.mp4")

# Process every Nth frame instead of every single frame. Recorded office
# footage is usually static enough that this saves a lot of compute without
# hurting detection quality. Set to 1 to process every frame.
FRAME_SKIP = int(os.environ.get("FRAME_SKIP", 5))

# ---------------------------------------------------------------------------
# YOLO MODEL
# ---------------------------------------------------------------------------
# Any ultralytics YOLO weights file. "yolov8n.pt" is the small/fast COCO
# model and downloads automatically on first run. Swap in a custom-trained
# .pt file here if you later train on office-specific objects.
MODEL_PATH = os.environ.get("MODEL_PATH", "yolov8n.pt")

CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", 0.5))

# ---------------------------------------------------------------------------
# UNWANTED OBJECTS
# ---------------------------------------------------------------------------
# Class names must match the labels the model outputs. For the stock COCO
# model (yolov8n.pt) valid names include: "cell phone", "knife", "scissors",
# "backpack", "handbag", "laptop", "bottle", "person", etc.
# Edit this set to match what "unwanted" means for your office policy.
UNWANTED_OBJECTS = {
    name.strip().lower()
    for name in os.environ.get(
        "UNWANTED_OBJECTS", "car , cell phone "
    ).split(",")
    if name.strip()
}

# ---------------------------------------------------------------------------
# SCREENSHOTS
# ---------------------------------------------------------------------------
SCREENSHOT_DIR = os.environ.get("SCREENSHOT_DIR", "screenshots")

# ---------------------------------------------------------------------------
# NOTIFICATION THROTTLING
# ---------------------------------------------------------------------------
# Minimum seconds between two notifications for the SAME object class, so a
# person standing in frame with a phone for 2 minutes doesn't trigger 100
# emails. Keyed per-class internally.
NOTIFICATION_COOLDOWN_SECONDS = int(os.environ.get("NOTIFICATION_COOLDOWN_SECONDS", 60))

# ---------------------------------------------------------------------------
# EMAIL (GMAIL)
# ---------------------------------------------------------------------------
# Use a Gmail "App Password", not your normal account password.
# https://myaccount.google.com/apppasswords (requires 2-Step Verification on).
# NEVER hardcode these — set them as environment variables before running:
#   export SENDER_EMAIL="you@gmail.com"
#   export SENDER_APP_PASSWORD="xxxx xxxx xxxx xxxx"
#   export RECEIVER_EMAILS="teammate1@company.com,teammate2@company.com"
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "namrathakunarapu@gmail.com")
SENDER_APP_PASSWORD = os.environ.get("SENDER_APP_PASSWORD", "agzlxegfxfazqiem")
RECEIVER_EMAILS = [
    e.strip() for e in os.environ.get("RECEIVER_EMAILS", "namrathakunarapu1@gmail.com").split(",") if e.strip()
]

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
