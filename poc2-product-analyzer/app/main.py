import time
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from .config import settings
from .utils import read_image_bgr
from .detector import ProductDetector
from .schemas import AnalyzeResponse, Detection

app = FastAPI(title="PoC2 Product Analyzer", version="1.0")

detector = ProductDetector(
    model_path=settings.model_path,
    conf_thr=settings.conf_thr,
    iou_thr=settings.iou_thr
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v2/analyze", response_model=AnalyzeResponse)
async def analyze(
    file: UploadFile = File(...),
    conf_thr: float = Query(default=None),
    iou_thr: float = Query(default=None),
):
    t0 = time.time()

    if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(status_code=415, detail="Unsupported file type")

    try:
        img = await read_image_bgr(file)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")

    # per-request overrides (like PoC-1 sliders)
    if conf_thr is not None:
        detector.conf_thr = conf_thr
    if iou_thr is not None:
        detector.iou_thr = iou_thr

    dets = detector.predict(img)
    max_conf = max([d["conf"] for d in dets], default=0.0)
    present = max_conf >= detector.conf_thr

    metrics = {
        "num_detections": len(dets),
        "thresholds_used": {"conf_thr": detector.conf_thr, "iou_thr": detector.iou_thr},
    }

    latency_ms = int((time.time() - t0) * 1000)

    return AnalyzeResponse(
        present=present,
        confidence=round(max_conf, 3),
        detections=[Detection(**d) for d in dets],
        metrics=metrics,
        latency_ms=latency_ms
    )
