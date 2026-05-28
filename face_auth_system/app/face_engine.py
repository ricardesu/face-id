import base64
import binascii
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
from fastapi import HTTPException

TOLERANCE = 0.34
TEMPLATE_SIZE = (96, 96)


def save_camera_frame(data_url: str, upload_dir: Path) -> Path:
    if not data_url or "," not in data_url:
        raise HTTPException(status_code=400, detail="Некорректный кадр Face ID.")

    _, raw_data = data_url.split(",", 1)
    try:
        image_bytes = base64.b64decode(raw_data, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Не удалось прочитать кадр камеры.") from exc

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Камера отправила пустой кадр.")

    destination = upload_dir / f"faceid_{uuid4().hex}.jpg"
    destination.write_bytes(image_bytes)
    return destination


def _read_gray_image(image_path: str | Path) -> np.ndarray:
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError("Кадр не найден или поврежден.")
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def _face_cascade() -> cv2.CascadeClassifier:
    cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(str(cascade_path))
    if cascade.empty():
        raise ValueError("OpenCV не смог загрузить модель детекции лица.")
    return cascade


def _detect_boxes(gray: np.ndarray) -> np.ndarray:
    return _face_cascade().detectMultiScale(
        gray,
        scaleFactor=1.08,
        minNeighbors=5,
        minSize=(90, 90),
    )


def detect_face(image_path: str | Path) -> bool:
    gray = _read_gray_image(image_path)
    return len(_detect_boxes(gray)) > 0


def encode_face(image_path: str | Path) -> np.ndarray:
    gray = _read_gray_image(image_path)
    boxes = _detect_boxes(gray)
    if len(boxes) == 0:
        raise ValueError("Лицо не обнаружено. Посмотрите в камеру и повторите попытку.")
    if len(boxes) > 1:
        raise ValueError("В кадре должно быть только одно лицо.")

    x, y, width, height = boxes[0]
    face = gray[y : y + height, x : x + width]
    face = cv2.equalizeHist(face)
    face = cv2.resize(face, TEMPLATE_SIZE, interpolation=cv2.INTER_AREA)
    template = face.astype(np.float32) / 255.0
    template = template - float(template.mean())
    norm = float(np.linalg.norm(template))
    if norm == 0:
        raise ValueError("Не удалось построить Face ID шаблон.")
    return (template / norm).flatten()


def compare_faces(known_template: np.ndarray, unknown_template: np.ndarray) -> tuple[bool, float]:
    distance = float(np.linalg.norm(known_template - unknown_template))
    return distance <= TOLERANCE, distance


def save_encoding(encoding: np.ndarray, destination: str | Path) -> None:
    np.save(str(destination), encoding)


def load_encoding(path: str | Path) -> np.ndarray:
    return np.load(str(path))
