from __future__ import annotations

from io import BytesIO
from pathlib import Path

import numpy as np
import tensorflow as tf
from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image, UnidentifiedImageError

APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "model" / "wafer_cnn.keras"
CLASS_NAMES = [
    "Center",
    "Donut",
    "Edge Local",
    "Edge Ring",
    "Local",
    "Scratch",
    "near full",
    "none",
    "random",
]
MAX_UPLOAD_BYTES = 5 * 1024 * 1024

app = FastAPI(title="Wafer CNN Classifier")
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))
model: tf.keras.Model | None = None


def get_model() -> tf.keras.Model:
    global model
    if model is None:
        if not MODEL_PATH.is_file():
            raise RuntimeError("분류 모델 파일을 찾을 수 없습니다. export_model.py를 실행하세요.")
        model = tf.keras.models.load_model(MODEL_PATH)
    return model


def render(request: Request, **context: object) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html", context)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return render(request, result=None, error=None)


@app.post("/predict", response_class=HTMLResponse)
async def predict(request: Request, image_file: UploadFile = File(...)) -> HTMLResponse:
    if image_file.content_type not in {"image/jpeg", "image/png"}:
        return render(request, result=None, error="JPG 또는 PNG 이미지 파일만 업로드할 수 있습니다.")

    content = await image_file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        return render(request, result=None, error="파일 크기는 5MB 이하여야 합니다.")

    try:
        with Image.open(BytesIO(content)) as image:
            image_array = np.asarray(image.convert("RGB").resize((64, 64)), dtype=np.float32) / 255.0
    except UnidentifiedImageError:
        return render(request, result=None, error="손상되었거나 지원하지 않는 이미지입니다.")

    probabilities = get_model().predict(np.expand_dims(image_array, axis=0), verbose=0)[0]
    predicted_index = int(np.argmax(probabilities))
    prediction_rows = [
        {"label": label, "probability": round(float(probability) * 100, 2)}
        for label, probability in zip(CLASS_NAMES, probabilities, strict=True)
    ]
    prediction_rows.sort(key=lambda item: item["probability"], reverse=True)

    result = {
        "file_name": image_file.filename,
        "label": CLASS_NAMES[predicted_index],
        "probability": round(float(probabilities[predicted_index]) * 100, 2),
        "is_donut": CLASS_NAMES[predicted_index] == "Donut",
        "predictions": prediction_rows,
    }
    return render(request, result=result, error=None)
