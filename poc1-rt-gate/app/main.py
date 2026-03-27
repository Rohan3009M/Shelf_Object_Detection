# import time
# from fastapi import FastAPI, File, UploadFile, HTTPException
# from .config import settings
# from .utils import read_image_bgr
# from .quality import validate_image_basic
# from .schemas import ValidateResponse

# app = FastAPI(title="PoC1 Real-Time Image Gate", version="1.0")

# @app.get("/health")
# def health():
#     return {"status": "ok"}

# @app.post("/v1/validate", response_model=ValidateResponse)
# async def validate(file: UploadFile = File(...)):
#     t0 = time.time()

#     # basic content-type check (not perfect, but quick)
#     if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
#         raise HTTPException(status_code=415, detail="Unsupported file type")

#     try:
#         img = await read_image_bgr(file)
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid image")

#     accept, reasons, metrics = validate_image_basic(
#         img_bgr=img,
#         blur_thr=settings.blur_thr,
#         dark_thr=settings.dark_thr,
#         bright_thr=settings.bright_thr,
#         min_w=settings.min_width,
#         min_h=settings.min_height
#     )

#     latency_ms = int((time.time() - t0) * 1000)

#     return ValidateResponse(
#         accept=accept,
#         reasons=reasons,
#         metrics=metrics,
#         latency_ms=latency_ms
#     )











# import time
# from fastapi import FastAPI, File, UploadFile, HTTPException

# from .config import settings
# from .utils import read_image_bgr
# from .quality import validate_image_basic
# from .schemas import ValidateResponse
# from .relevance import ShelfFridgeDetector

# app = FastAPI(title="PoC1 Real-Time Image Gate", version="1.1")

# # load YOLO once at startup
# sf_detector = ShelfFridgeDetector(
#     model_path=settings.yolo_model_path,
#     conf_thr=settings.shelf_conf_thr
# )

# @app.get("/health")
# def health():
#     return {"status": "ok"}

# @app.post("/v1/validate", response_model=ValidateResponse)
# async def validate(file: UploadFile = File(...)):
#     t0 = time.time()

#     if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
#         raise HTTPException(status_code=415, detail="Unsupported file type")

#     try:
#         img = await read_image_bgr(file)
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid image")

#     # 1) basic quality checks
#     accept, reasons, metrics = validate_image_basic(
#         img_bgr=img,
#         blur_thr=settings.blur_thr,
#         dark_thr=settings.dark_thr,
#         bright_thr=settings.bright_thr,
#         min_w=settings.min_width,
#         min_h=settings.min_height
#     )

#     # 2) relevance (shelf/fridge) check
#     present, conf, bbox, coverage = sf_detector.detect(img)
#     metrics["shelf_fridge_present"] = present
#     metrics["shelf_fridge_conf"] = round(conf, 3)
#     metrics["shelf_fridge_bbox"] = bbox
#     metrics["shelf_fridge_coverage_pct"] = round(coverage, 4)

#     if not present:
#         reasons.append("irrelevant")            # random object, not shelf/fridge
#     elif coverage < settings.min_coverage_pct:
#         reasons.append("not_in_frame")          # shelf present but too small

#     accept = len(reasons) == 0

#     return ValidateResponse(
#         accept=accept,
#         reasons=reasons,
#         metrics=metrics,
#         latency_ms=int((time.time() - t0) * 1000),
#     )















import time
from fastapi import FastAPI, File, UploadFile, HTTPException, Query

from .config import settings
from .utils import read_image_bgr
from .quality import validate_image_basic
from .schemas import ValidateResponse
from .relevance import ShelfFridgeDetector

app = FastAPI(title="PoC1 Real-Time Image Gate", version="1.2")

sf_detector = ShelfFridgeDetector(
    model_path=settings.yolo_model_path,
    conf_thr=settings.shelf_conf_thr
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v1/validate", response_model=ValidateResponse)
async def validate(
    file: UploadFile = File(...),

    # ---- Optional overrides (if not provided, uses config.py defaults) ----
    blur_thr: float = Query(default=None),
    dark_thr: float = Query(default=None),
    bright_thr: float = Query(default=None),
    min_width: int = Query(default=None),
    min_height: int = Query(default=None),
    shelf_conf_thr: float = Query(default=None),
    min_coverage_pct: float = Query(default=None),
):
    t0 = time.time()

    if file.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(status_code=415, detail="Unsupported file type")

    try:
        img = await read_image_bgr(file)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid image")

    # resolve thresholds (override > settings)
    blur_thr = settings.blur_thr if blur_thr is None else blur_thr
    dark_thr = settings.dark_thr if dark_thr is None else dark_thr
    bright_thr = settings.bright_thr if bright_thr is None else bright_thr
    min_width = settings.min_width if min_width is None else min_width
    min_height = settings.min_height if min_height is None else min_height
    shelf_conf_thr = settings.shelf_conf_thr if shelf_conf_thr is None else shelf_conf_thr
    min_coverage_pct = settings.min_coverage_pct if min_coverage_pct is None else min_coverage_pct

    # 1) quality checks
    accept, reasons, metrics = validate_image_basic(
        img_bgr=img,
        blur_thr=blur_thr,
        dark_thr=dark_thr,
        bright_thr=bright_thr,
        min_w=min_width,
        min_h=min_height
    )

    # 2) relevance checks (use per-request conf threshold)
    sf_detector.conf_thr = shelf_conf_thr
    present, conf, bbox, coverage = sf_detector.detect(img)

    metrics["shelf_fridge_present"] = present
    metrics["shelf_fridge_conf"] = round(conf, 3)
    metrics["shelf_fridge_bbox"] = bbox
    metrics["shelf_fridge_coverage_pct"] = round(coverage, 4)

    # also return the thresholds actually used (super useful for debugging)
    metrics["thresholds_used"] = {
        "blur_thr": blur_thr,
        "dark_thr": dark_thr,
        "bright_thr": bright_thr,
        "min_width": min_width,
        "min_height": min_height,
        "shelf_conf_thr": shelf_conf_thr,
        "min_coverage_pct": min_coverage_pct,
    }

    if not present:
        reasons.append("irrelevant")
    elif coverage < min_coverage_pct:
        reasons.append("not_in_frame")

    accept = len(reasons) == 0

    return ValidateResponse(
        accept=accept,
        reasons=reasons,
        metrics=metrics,
        latency_ms=int((time.time() - t0) * 1000),
    )
