# -*- coding: utf-8 -*-
"""
Traffic monitoring backend with YOLOv8 inference and Prometheus metrics.
"""

import base64
import json
import logging
import os
import time
from logging.handlers import RotatingFileHandler

import cv2
import numpy as np
from flask import Flask, Response, jsonify, request
from flask_cors import CORS
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from ultralytics import YOLO

APP_START_TIME = time.time()
LOG_DIR = os.environ.get("LOG_DIR", "logs")
LOG_FILE = os.path.join(LOG_DIR, "traffic_backend.log")
MODEL_PATH = os.environ.get("MODEL_PATH", "yolov8n.pt")
VEHICLE_CLASSES = {"car", "truck", "bus", "motorcycle", "motorbike"}

os.makedirs(LOG_DIR, exist_ok=True)

app = Flask(__name__)
CORS(app)


class JsonFormatter(logging.Formatter):
    """Emit compact JSON logs for console and file handlers."""

    def format(self, record):
        payload = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if hasattr(record, "extra"):
            payload.update(record.extra)
        return json.dumps(payload)


def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = JsonFormatter()

    file_handler = RotatingFileHandler(LOG_FILE, maxBytes=10 * 1024 * 1024, backupCount=5)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    return logger


logger = setup_logger("traffic_backend")

REQUEST_COUNT = Counter("traffic_requests_total", "Total detection requests")
REQUEST_ERRORS = Counter("traffic_request_errors_total", "Total failed detection requests")
DETECTION_TIME = Histogram(
    "traffic_detection_seconds",
    "Detection inference duration",
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0],
)
VEHICLES_TOTAL = Counter("traffic_vehicles_detected_total", "Total vehicles detected", ["vehicle_class"])
TRAFFIC_LEVEL = Counter("traffic_level_total", "Traffic level classifications", ["level"])
ACTIVE_REQUESTS = Gauge("traffic_active_requests", "Currently processing requests")
LAST_INFERENCE_SECONDS = Gauge("traffic_last_inference_seconds", "Duration of the most recent detection request")
LAST_DETECTED_VEHICLES = Gauge("traffic_last_detected_vehicles", "Vehicles detected during the most recent request")
APP_UP = Gauge("traffic_backend_up", "Backend process availability")
APP_UP.set(1)

logger.info("Loading model", extra={"extra": {"model_path": MODEL_PATH}})
model = YOLO(MODEL_PATH)
MODEL_READY = True
logger.info("Model loaded successfully")


def decode_image(data_url: str) -> np.ndarray:
    """Decode a base64 data URL into an OpenCV BGR image."""
    _, encoded = data_url.split(",", 1)
    img_bytes = base64.b64decode(encoded)
    array = np.frombuffer(img_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    return image


def classify_traffic(total: int) -> dict:
    if total <= 6:
        return {"level": "Low Traffic", "color": "low"}
    if total <= 15:
        return {"level": "Moderate Traffic", "color": "moderate"}
    return {"level": "High Traffic", "color": "high"}


def precision_to_imgsz(level: int) -> int:
    return {1: 512, 2: 640, 3: 768}.get(level, 640)


@app.route("/health", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "model": MODEL_PATH,
            "model_ready": MODEL_READY,
            "uptime_seconds": round(time.time() - APP_START_TIME, 2),
        }
    )


@app.route("/metrics", methods=["GET"])
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/detect", methods=["POST"])
def detect():
    REQUEST_COUNT.inc()
    ACTIVE_REQUESTS.inc()
    started_at = time.time()

    try:
        response, total_vehicles = _run_detect()
        LAST_DETECTED_VEHICLES.set(total_vehicles)
        return response
    except Exception as exc:
        REQUEST_ERRORS.inc()
        logger.exception("Detection failed", extra={"extra": {"error": str(exc)}})
        return jsonify({"error": str(exc)}), 500
    finally:
        elapsed = time.time() - started_at
        DETECTION_TIME.observe(elapsed)
        LAST_INFERENCE_SECONDS.set(elapsed)
        ACTIVE_REQUESTS.dec()


def _run_detect():
    """Run YOLOv8 detection and return a Flask response with the vehicle count."""
    data = request.get_json(force=True)

    if "image" not in data:
        return (jsonify({"error": "No image provided"}), 400), 0

    confidence = max(0.1, min(0.95, float(data.get("confidence", 0.45))))
    precision_level = int(data.get("precision_level", 2))
    inference_size = precision_to_imgsz(precision_level)

    try:
        image = decode_image(data["image"])
    except Exception as exc:
        return (jsonify({"error": f"Invalid image data: {str(exc)}"}), 400), 0

    logger.info(
        "Running detection",
        extra={"extra": {"confidence": confidence, "precision_level": precision_level, "imgsz": inference_size}},
    )

    results = model.predict(image, conf=confidence, imgsz=inference_size, iou=0.5, verbose=False)
    boxes = results[0].boxes
    names = results[0].names

    detections = []
    counts = {"car": 0, "truck": 0, "bus": 0, "motorcycle": 0}
    total_confidence = 0.0

    for box in boxes:
        cls_name = names[int(box.cls)]
        if cls_name == "motorbike":
            cls_name = "motorcycle"
        if cls_name not in VEHICLE_CLASSES:
            continue

        score = float(box.conf)
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        detections.append(
            {
                "class": cls_name,
                "score": round(score, 4),
                "bbox": [round(x1), round(y1), round(x2 - x1), round(y2 - y1)],
            }
        )
        counts[cls_name] += 1
        total_confidence += score
        VEHICLES_TOTAL.labels(vehicle_class=cls_name).inc()

    total_vehicles = len(detections)
    avg_confidence = round(total_confidence / total_vehicles, 4) if total_vehicles else 0.0
    traffic = classify_traffic(total_vehicles)
    TRAFFIC_LEVEL.labels(level=traffic["color"]).inc()

    logger.info(
        "Detection complete",
        extra={
            "extra": {
                "total_vehicles": total_vehicles,
                "avg_confidence": avg_confidence,
                "traffic_color": traffic["color"],
            }
        },
    )

    response = jsonify(
        {
            "detections": detections,
            "counts": counts,
            "total_vehicles": total_vehicles,
            "avg_confidence": avg_confidence,
            "traffic_level": traffic["level"],
            "traffic_color": traffic["color"],
        }
    )
    return response, total_vehicles


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
