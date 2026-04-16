"""
Face validation + auto-crop — runs on selfies before they're used for PuLID or
LoRA training. Rejects bad inputs early so the expensive training/generation
doesn't produce garbage identity.

Checks:
  1. Single face in frame (multi-face shots rejected)
  2. Face size >= 512px on its longer axis (small-face shots rejected)
  3. Face sharpness score above threshold (blur rejected)
  4. Not a filtered/beautified Instagram-style over-smoothed skin (flagged as warning)

Auto-crops to a square face-centered tile at 1024px for LoRA training.
For PuLID, returns the raw cropped image.

Invocation in n8n:
  Code node (Python, runOnceForEachItem)
  Input: { image_url } (Drive or Slack file URL)
  Output: { valid, reason, cropped_url, face_px, sharpness_score, warning }
          If valid=true, binary.data contains the cropped PNG.
"""

from io import BytesIO
import requests
import cv2
import numpy as np

# Haar cascade for face detection (built into OpenCV; no model download needed)
FACE_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

MIN_FACE_PX = 512
MIN_SHARPNESS = 80.0   # Laplacian variance threshold
CROP_OUTPUT_PX = 1024
FACE_MARGIN_FRACTION = 0.4  # crop includes 40% margin on each side of face bbox


def load_image_from_url(url: str) -> np.ndarray:
    """Download image, return as OpenCV BGR array."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    arr = np.frombuffer(response.content, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("could not decode image")
    return img


def detect_faces(img: np.ndarray) -> list:
    """Return list of (x, y, w, h) face bboxes."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)
    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=6, minSize=(100, 100)
    )
    return [tuple(map(int, f)) for f in faces]


def sharpness_score(img: np.ndarray) -> float:
    """Laplacian variance — higher = sharper. Below 80 is generally too blurry."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def crop_square_around_face(img: np.ndarray, face_bbox: tuple,
                             output_size: int = CROP_OUTPUT_PX) -> np.ndarray:
    """Crop a square centered on the face with margin, resize to output_size."""
    x, y, w, h = face_bbox
    cx, cy = x + w // 2, y + h // 2
    long_edge = max(w, h)
    side = int(long_edge * (1 + 2 * FACE_MARGIN_FRACTION))

    half = side // 2
    h_img, w_img = img.shape[:2]

    # Clamp to image bounds
    x0 = max(0, cx - half)
    y0 = max(0, cy - half)
    x1 = min(w_img, cx + half)
    y1 = min(h_img, cy + half)

    # If clamping made it non-square, trim the longer axis
    w_crop = x1 - x0
    h_crop = y1 - y0
    if w_crop != h_crop:
        size = min(w_crop, h_crop)
        x0 = x0 + (w_crop - size) // 2
        y0 = y0 + (h_crop - size) // 2
        x1 = x0 + size
        y1 = y0 + size

    cropped = img[y0:y1, x0:x1]
    resized = cv2.resize(cropped, (output_size, output_size), interpolation=cv2.INTER_LANCZOS4)
    return resized


def validate_and_crop(image_url: str) -> dict:
    try:
        img = load_image_from_url(image_url)
    except Exception as e:
        return {"valid": False, "reason": f"could not load image: {e}"}

    faces = detect_faces(img)
    if len(faces) == 0:
        return {"valid": False, "reason": "no face detected"}
    if len(faces) > 1:
        return {"valid": False, "reason": f"{len(faces)} faces detected; need exactly 1"}

    face = faces[0]
    face_px = max(face[2], face[3])
    if face_px < MIN_FACE_PX:
        return {
            "valid": False,
            "reason": f"face too small: {face_px}px (need >= {MIN_FACE_PX}px)",
            "face_px": face_px,
        }

    score = sharpness_score(img)
    if score < MIN_SHARPNESS:
        return {
            "valid": False,
            "reason": f"image too blurry (sharpness={score:.1f}, need >= {MIN_SHARPNESS})",
            "sharpness_score": score,
        }

    cropped = crop_square_around_face(img, face)

    # Encode as PNG
    ok, buffer = cv2.imencode(".png", cropped, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    if not ok:
        return {"valid": False, "reason": "encoding failed"}

    warning = None
    # Skin-smoothness heuristic: low edge density inside face bbox = suspected filter
    fx, fy, fw, fh = face
    face_region = img[fy:fy + fh, fx:fx + fw]
    edges = cv2.Canny(face_region, 50, 150)
    edge_density = float(edges.sum()) / max(1, face_region.shape[0] * face_region.shape[1])
    if edge_density < 2.0:
        warning = "possibly over-filtered/beautified — reduces LoRA/PuLID identity quality"

    return {
        "valid": True,
        "face_px": face_px,
        "sharpness_score": score,
        "edge_density": edge_density,
        "warning": warning,
        "cropped_bytes": buffer.tobytes(),
    }


# ---- n8n Code node entry point ----

item = items[0]
input_json = item.get("json", {})
image_url = input_json["image_url"]

result = validate_and_crop(image_url)

if result["valid"]:
    cropped_bytes = result.pop("cropped_bytes")
    return [{
        "json": result,
        "binary": {
            "data": {
                "data": cropped_bytes,
                "mimeType": "image/png",
                "fileName": "face_cropped.png",
            }
        }
    }]
else:
    return [{"json": result}]
