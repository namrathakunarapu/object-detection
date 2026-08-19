"""
generate_sample_video.py
-------------------------
Builds a short test video (sample_videos/office_test.mp4) out of REAL
photographs, so you can run the full detection + email pipeline end-to-end
before pointing it at your actual office recordings.

Why real photos and not a synthetic/drawn video? YOLO is trained on real
photographs. Hand-drawn rectangles/shapes meant to represent a "phone" or
"knife" will NOT be reliably detected by a COCO-trained model — testing
against them would give you false confidence. Real photos with real,
verifiable detections make this a genuine test of the pipeline.

The two photos used here (bus.jpg, zidane.jpg) ship inside the `ultralytics`
pip package itself (ultralytics/assets/), so this script needs no internet
access and works offline once you've `pip install`-ed requirements.txt.
They reliably contain "person" and "bus" — two real COCO classes — which we
use as stand-in "unwanted objects" purely to prove every stage of the
pipeline (detect -> screenshot -> email) actually works.

IMPORTANT: bus/person are just convenient real, detectable classes for this
smoke test. For your actual office use case (e.g. detecting a phone, knife,
or scissors on desks), you'll need to supply your own recorded office
footage that actually contains those objects — see README.md.
"""

import pathlib

import cv2
import ultralytics

OUTPUT_DIR = pathlib.Path(__file__).parent / "sample_videos"
OUTPUT_PATH = OUTPUT_DIR / "office_test1.mp4"

# Real photos bundled inside the ultralytics package — no download needed.
ASSETS_DIR = pathlib.Path(ultralytics.__file__).parent / "assets"
IMAGES = ["zidane.jpg", "bus.jpg", "zidane.jpg", "bus.jpg"]  # simple loop for a few seconds of footage

FPS = 2  # low fps is fine — this is a still-image slideshow standing in for video
SECONDS_PER_IMAGE = 3


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    frames = []
    for name in IMAGES:
        img_path = ASSETS_DIR / name
        frame = cv2.imread(str(img_path))
        if frame is None:
            raise FileNotFoundError(f"Could not read bundled asset: {img_path}")
        frames.append(frame)

    height, width = frames[0].shape[:2]
    # Resize every frame to match the first frame's dimensions.
    frames = [cv2.resize(f, (width, height)) for f in frames]

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(OUTPUT_PATH), fourcc, FPS, (width, height))

    for frame in frames:
        for _ in range(FPS * SECONDS_PER_IMAGE):
            writer.write(frame)

    writer.release()
    print(f"Sample test video written to: {OUTPUT_PATH}")
    print(f"Duration: ~{len(IMAGES) * SECONDS_PER_IMAGE}s at {FPS} fps, {width}x{height}")
    print("Contains real, YOLO-detectable classes: 'person' and 'bus'.")


if __name__ == "__main__":
    main()
