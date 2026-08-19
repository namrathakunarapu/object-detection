# Unwanted Object Detector (Office Video)

Detects unwanted objects in recorded office video using YOLO, and emails the
team a screenshot + details whenever one is found.

## Pipeline

```
Recorded office video
        │
        ▼
OpenCV reads video frame-by-frame
        │
        ▼
YOLO detects objects
        │
        ▼
Check whether detected object is unwanted
        │
        ▼ (if yes)
Capture screenshot (with bounding box drawn)
        │
        ▼
Build notification: object + confidence + timestamp + screenshot
        │
        ▼
Send email via Gmail
```

## Project structure

```
unwanted_object_detector/
├── config.py                  # all settings (model, thresholds, unwanted objects, email)
├── detector.py                 # OpenCV + YOLO pipeline
├── email_notifier.py            # Gmail sending logic
├── main.py                      # CLI entry point
├── generate_sample_video.py      # builds a real, YOLO-detectable test video (no internet needed)
├── test_email.py                 # isolated test of just the Gmail-sending step
├── requirements.txt
├── sample_videos/                # generated test video goes here
└── screenshots/                  # saved automatically at runtime
```

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

The first run will auto-download the YOLOv8n weights (~6MB) if you use the
default `yolov8n.pt` model.

## 2. Set up Gmail sending

Gmail requires an **App Password** (not your normal password) to send mail
via SMTP:

1. Turn on 2-Step Verification on the sending Gmail account.
2. Go to https://myaccount.google.com/apppasswords and generate a password
   for "Mail".
3. Export the following environment variables before running:

```bash
export SENDER_EMAIL="you@gmail.com"
export SENDER_APP_PASSWORD="xxxx xxxx xxxx xxxx"
export RECEIVER_EMAILS="teammate1@company.com,teammate2@company.com"
```

Never commit these to source control — they're read from the environment,
not hardcoded.

## 3. Configure what counts as "unwanted"

Edit the `UNWANTED_OBJECTS` env var (or the default in `config.py`). The
default model (`yolov8n.pt`) is trained on the 80 COCO classes, so any of
those names work out of the box, e.g.:

```bash
export UNWANTED_OBJECTS="cell phone,knife,scissors,handbag"
```

Common COCO class names you might care about for an office: `cell phone`,
`knife`, `scissors`, `backpack`, `handbag`, `bottle`, `laptop`, `person`
(e.g., for after-hours intrusion detection).

If your "unwanted objects" aren't standard COCO classes (e.g., a specific
company badge, a prohibited tool, a specific piece of equipment), you'll
need to train a custom YOLO model on your own labeled images and point
`MODEL_PATH` at those weights — the rest of the pipeline stays the same.

## 4. Test it end-to-end before using real footage

You don't have real office recordings yet, and this environment has no
access to stock video/image sites, so a truly synthetic "office video with
a knife/phone in it" isn't something that can be faked convincingly — YOLO
is trained on real photos, and hand-drawn shapes won't be reliably detected.
Instead, this project includes a way to prove every real stage of the
pipeline works, using real photos that ship inside the `ultralytics`
package itself (no internet needed):

**Step A — generate a real, YOLO-detectable test video:**

```bash
python generate_sample_video.py
```

This writes `sample_videos/office_test.mp4`, built from real photos bundled
in the `ultralytics` pip package. It reliably contains the real COCO
classes `person` and `bus` — not your actual target objects, but real,
detectable ones that prove detection → screenshot → email actually fires.

**Step B — test just the email step (fastest sanity check):**

```bash
export SENDER_EMAIL="you@gmail.com"
export SENDER_APP_PASSWORD="xxxx xxxx xxxx xxxx"
export RECEIVER_EMAILS="teammate1@company.com"
python test_email.py
```

This sends one real email with a placeholder screenshot attached, so you
can confirm your Gmail credentials work before running the full pipeline.

**Step C — run the full pipeline against the sample video:**

```bash
export UNWANTED_OBJECTS="person,bus"
export NOTIFICATION_COOLDOWN_SECONDS=5
python main.py --video sample_videos/office_test.mp4
```

You should see log lines for each detection, screenshots appear in
`screenshots/`, and an email land in your inbox with a screenshot attached.

**Step D — switch to your real use case:**

Once the pipeline is proven, swap in:
1. Your actual recorded office video (`--video path/to/real_recording.mp4`)
2. Your real target classes, e.g. `export UNWANTED_OBJECTS="cell phone,knife,scissors"`

Detection quality on your real objects depends entirely on your real
footage — object visibility, lighting, and camera angle all matter. If your
"unwanted objects" aren't standard COCO classes at all (e.g. a specific
badge or tool), you'll need to train a custom YOLO model on labeled images
of that object and point `MODEL_PATH` at those weights.

## 5. Run it against your own footage

Single video:

```bash
python main.py --video office_recording.mp4
```

Whole folder of recordings:

```bash
python main.py --video ./recordings --batch
```

Screenshots are saved to `screenshots/` and each detection (subject to the
per-object cooldown) triggers an email with the screenshot attached.

## Tuning notes

- `CONFIDENCE_THRESHOLD` (default 0.5) — raise it to cut down on false
  positives, lower it if you're missing real detections.
- `FRAME_SKIP` (default 5) — process every 5th frame. Increase for faster
  processing of long recordings, decrease if objects appear only briefly.
- `NOTIFICATION_COOLDOWN_SECONDS` (default 60) — minimum gap between two
  emails for the *same* object class, so one object sitting in frame for
  a while doesn't flood the team's inbox. Screenshots are still saved for
  every detection regardless of cooldown.

## Extending this later

- **Custom classes**: train a YOLOv8 model on your own labeled "unwanted
  object" images with `ultralytics`'s training CLI, then swap `MODEL_PATH`.
- **Live camera instead of recordings**: set `VIDEO_SOURCE=0` (or another
  camera index) — the OpenCV `VideoCapture` call works the same way.
- **Slack/Teams instead of email**: `email_notifier.py` is isolated
  specifically so you can add a `slack_notifier.py` alongside it and call
  both from `detector.py`.
