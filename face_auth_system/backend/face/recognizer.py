import base64
import json
from dataclasses import dataclass

import cv2
import numpy as np
from sqlalchemy.orm import Session

from config import get_settings
from models.user import User


settings = get_settings()
FACE_SIZE = 160
DCT_SIZE = 32
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
FACE_CASCADE = cv2.CascadeClassifier(CASCADE_PATH)


@dataclass
class MatchResult:
    user: User | None
    confidence: float
    message: str


def decode_image(image_data: str) -> np.ndarray:
    if "," in image_data:
        image_data = image_data.split(",", 1)[1]
    try:
        raw = base64.b64decode(image_data, validate=True)
    except Exception as exc:
        raise ValueError("Invalid base64 image") from exc

    buffer = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Could not decode image")
    return image


def _detect_single_face(gray: np.ndarray) -> tuple[int, int, int, int]:
    if FACE_CASCADE.empty():
        raise ValueError("OpenCV face detector was not loaded")

    scale = 0.6 if max(gray.shape[:2]) > 720 else 1.0
    probe = cv2.resize(gray, (0, 0), fx=scale, fy=scale) if scale < 1 else gray
    faces = FACE_CASCADE.detectMultiScale(
        probe,
        scaleFactor=1.08,
        minNeighbors=6,
        minSize=(80, 80),
        flags=cv2.CASCADE_SCALE_IMAGE,
    )
    if len(faces) == 0:
        raise ValueError("Face not found. Look into the camera and improve lighting.")
    if len(faces) > 1:
        raise ValueError("Multiple faces detected. Keep only one person in the frame.")

    x, y, w, h = faces[0]
    if scale < 1:
        x, y, w, h = [int(value / scale) for value in (x, y, w, h)]
    return x, y, w, h


def _crop_face(gray: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    x, y, w, h = box
    pad_x = int(w * 0.18)
    pad_y = int(h * 0.22)
    x1 = max(0, x - pad_x)
    y1 = max(0, y - pad_y)
    x2 = min(gray.shape[1], x + w + pad_x)
    y2 = min(gray.shape[0], y + h + pad_y)
    face = gray[y1:y2, x1:x2]
    if face.size == 0:
        raise ValueError("Could not crop face")
    return face


def encode_face_from_image(image_data: str) -> list[float]:
    bgr = decode_image(image_data)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    box = _detect_single_face(gray)
    face = _crop_face(gray, box)

    face = cv2.resize(face, (FACE_SIZE, FACE_SIZE), interpolation=cv2.INTER_AREA)
    face = cv2.equalizeHist(face)
    face = cv2.GaussianBlur(face, (3, 3), 0)

    normalized = face.astype(np.float32) / 255.0
    dct = cv2.dct(normalized)
    embedding = dct[:DCT_SIZE, :DCT_SIZE].flatten()
    embedding[0] = 0.0
    norm = float(np.linalg.norm(embedding))
    if norm == 0:
        raise ValueError("Could not build face embedding")
    return (embedding / norm).astype(float).tolist()


def dumps_embedding(embedding: list[float]) -> str:
    return json.dumps(embedding, separators=(",", ":"))


def loads_embedding(value: str) -> np.ndarray:
    return np.asarray(json.loads(value), dtype=np.float64)


def _cosine_similarity(left: np.ndarray, right: np.ndarray) -> float:
    left_norm = float(np.linalg.norm(left))
    right_norm = float(np.linalg.norm(right))
    if left_norm == 0 or right_norm == 0:
        return -1.0
    return float(np.dot(left, right) / (left_norm * right_norm))


def match_face(db: Session, frame: str) -> MatchResult:
    try:
        probe = np.asarray(encode_face_from_image(frame), dtype=np.float64)
    except ValueError as exc:
        return MatchResult(user=None, confidence=0, message=str(exc))

    users = db.query(User).filter(User.face_embedding.isnot(None)).all()
    candidates: list[tuple[User, float]] = []
    for user in users:
        try:
            known = loads_embedding(user.face_embedding)
        except (TypeError, ValueError, json.JSONDecodeError):
            continue
        if known.shape != probe.shape:
            continue
        candidates.append((user, _cosine_similarity(known, probe)))

    if not candidates:
        return MatchResult(user=None, confidence=0, message="No registered face embeddings")

    best_user, similarity = max(candidates, key=lambda item: item[1])
    confidence = max(0.0, min(1.0, similarity))
    if confidence >= settings.face_match_threshold:
        return MatchResult(user=best_user, confidence=confidence, message="Face matched")
    return MatchResult(user=None, confidence=confidence, message="Face does not match registered users")


def open_local_camera(camera_index: int = 0) -> cv2.VideoCapture:
    """Utility for lab demos where the backend machine owns the webcam."""
    return cv2.VideoCapture(camera_index)
