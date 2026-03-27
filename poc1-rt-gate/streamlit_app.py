# import io
# import requests
# import streamlit as st
# from PIL import Image, ImageDraw, ImageFont

# st.set_page_config(page_title="PoC-1 Visual Validator", layout="wide")

# API_URL = st.sidebar.text_input("FastAPI URL", "http://localhost:8000/v1/validate")

# st.title("PoC-1: Shelf/Fridge Image Validator (Visual Debugger)")

# uploaded = st.file_uploader("Upload an image (jpg/png)", type=["jpg", "jpeg", "png"])

# def draw_bbox(img_pil: Image.Image, bbox, label: str = ""):
#     """bbox is [x1,y1,x2,y2] in pixel coords"""
#     if bbox is None:
#         return img_pil
#     out = img_pil.copy()
#     draw = ImageDraw.Draw(out)

#     x1, y1, x2, y2 = bbox
#     # draw rectangle (PIL doesn't do thickness directly; draw multiple)
#     for t in range(3):
#         draw.rectangle([x1 - t, y1 - t, x2 + t, y2 + t], outline="red")
#     if label:
#         # text background
#         tw, th = draw.textbbox((0,0), label)[2:]
#         draw.rectangle([x1, max(0, y1 - th - 6), x1 + tw + 8, y1], fill="red")
#         draw.text((x1 + 4, max(0, y1 - th - 4)), label, fill="white")
#     return out

# def to_pixel_bbox(bbox_norm_or_px, img_w, img_h):
#     """
#     Our FastAPI currently returns bbox in pixel coords from YOLO (xyxy in pixels).
#     If you ever return normalized coords, you can detect and convert here.
#     """
#     if bbox_norm_or_px is None:
#         return None

#     x1, y1, x2, y2 = bbox_norm_or_px
#     # Heuristic: if values are <= 1.5, assume normalized
#     if max(x1, y1, x2, y2) <= 1.5:
#         x1 *= img_w; x2 *= img_w
#         y1 *= img_h; y2 *= img_h

#     # clamp
#     x1 = max(0, min(img_w - 1, int(x1)))
#     y1 = max(0, min(img_h - 1, int(y1)))
#     x2 = max(0, min(img_w - 1, int(x2)))
#     y2 = max(0, min(img_h - 1, int(y2)))
#     return [x1, y1, x2, y2]

# if uploaded:
#     img_bytes = uploaded.read()
#     img_pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")
#     w, h = img_pil.size

#     st.subheader("Input Image")
#     st.image(img_pil, use_container_width=True)

#     if st.button("Validate via FastAPI"):
#         with st.spinner("Calling /v1/validate ..."):
#             files = {"file": (uploaded.name, img_bytes, uploaded.type)}
#             try:
#                 resp = requests.post(API_URL, files=files, timeout=30)
#             except Exception as e:
#                 st.error(f"Request failed: {e}")
#                 st.stop()

#         if resp.status_code != 200:
#             st.error(f"API Error {resp.status_code}: {resp.text}")
#             st.stop()

#         data = resp.json()

#         col1, col2 = st.columns([1, 1])

#         with col1:
#             st.subheader("Result")
#             st.metric("ACCEPT", "✅ YES" if data.get("accept") else "❌ NO")
#             st.write("**Reasons**:", data.get("reasons", []))
#             st.write("**Latency (ms)**:", data.get("latency_ms"))

#         with col2:
#             st.subheader("Metrics")
#             st.json(data.get("metrics", {}))

#         # Draw bbox if present
#         metrics = data.get("metrics", {})
#         bbox = metrics.get("shelf_fridge_bbox")
#         conf = metrics.get("shelf_fridge_conf", None)
#         coverage = metrics.get("shelf_fridge_coverage_pct", None)

#         bbox_px = to_pixel_bbox(bbox, w, h)
#         label = ""
#         if conf is not None:
#             label += f"conf={conf}"
#         if coverage is not None:
#             label += f"  cov={coverage}"

#         st.subheader("Visual Debug (BBox Overlay)")
#         img_out = draw_bbox(img_pil, bbox_px, label=label)
#         st.image(img_out, use_container_width=True)
# else:
#     st.info("Upload an image to start.")











# import io
# import requests
# import streamlit as st
# from PIL import Image, ImageDraw

# st.set_page_config(page_title="PoC-1 Visual Validator", layout="wide")

# st.sidebar.header("API & Threshold Tuning")
# API_BASE = st.sidebar.text_input("FastAPI Base URL", "http://localhost:8000")
# API_URL = f"{API_BASE.rstrip('/')}/v1/validate"

# # Sliders (tune ranges as you learn)
# blur_thr = st.sidebar.slider("Blur threshold (Laplacian var)", 0.0, 500.0, 120.0, 1.0)
# dark_thr = st.sidebar.slider("Too dark threshold (mean gray)", 0.0, 120.0, 45.0, 1.0)
# bright_thr = st.sidebar.slider("Too bright threshold (mean gray)", 120.0, 255.0, 220.0, 1.0)

# min_width = st.sidebar.slider("Min width", 0, 2000, 640, 10)
# min_height = st.sidebar.slider("Min height", 0, 2000, 480, 10)

# shelf_conf_thr = st.sidebar.slider("Shelf/Fridge YOLO conf", 0.0, 1.0, 0.40, 0.01)
# min_coverage_pct = st.sidebar.slider("Min coverage % (bbox/image)", 0.0, 0.80, 0.12, 0.01)

# st.sidebar.caption("Tip: Raise YOLO conf if random images get boxes. Raise coverage if shelf is too small in frame.")

# st.title("PoC-1: Shelf/Fridge Image Validator (Visual Debug + Threshold Tuning)")

# uploaded = st.file_uploader("Upload an image (jpg/png)", type=["jpg", "jpeg", "png"])

# def draw_bbox(img_pil: Image.Image, bbox, label: str = ""):
#     if bbox is None:
#         return img_pil
#     out = img_pil.copy()
#     draw = ImageDraw.Draw(out)
#     x1, y1, x2, y2 = bbox
#     for t in range(3):
#         draw.rectangle([x1 - t, y1 - t, x2 + t, y2 + t], outline="red")
#     if label:
#         draw.rectangle([x1, max(0, y1 - 22), x1 + max(80, len(label) * 7), y1], fill="red")
#         draw.text((x1 + 4, max(0, y1 - 18)), label, fill="white")
#     return out

# def to_pixel_bbox(bbox, img_w, img_h):
#     if bbox is None:
#         return None
#     x1, y1, x2, y2 = bbox
#     # if normalized
#     if max(x1, y1, x2, y2) <= 1.5:
#         x1 *= img_w; x2 *= img_w
#         y1 *= img_h; y2 *= img_h
#     return [
#         max(0, min(img_w - 1, int(x1))),
#         max(0, min(img_h - 1, int(y1))),
#         max(0, min(img_w - 1, int(x2))),
#         max(0, min(img_h - 1, int(y2))),
#     ]

# if uploaded:
#     img_bytes = uploaded.read()
#     img_pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")
#     w, h = img_pil.size

#     colA, colB = st.columns([1, 1])
#     with colA:
#         st.subheader("Input")
#         st.image(img_pil, use_container_width=True)

#     if st.button("Validate (with current sliders)"):
#         params = {
#             "blur_thr": blur_thr,
#             "dark_thr": dark_thr,
#             "bright_thr": bright_thr,
#             "min_width": min_width,
#             "min_height": min_height,
#             "shelf_conf_thr": shelf_conf_thr,
#             "min_coverage_pct": min_coverage_pct,
#         }

#         with st.spinner("Calling FastAPI..."):
#             files = {"file": (uploaded.name, img_bytes, uploaded.type)}
#             resp = requests.post(API_URL, params=params, files=files, timeout=60)

#         if resp.status_code != 200:
#             st.error(f"API Error {resp.status_code}: {resp.text}")
#             st.stop()

#         data = resp.json()
#         metrics = data.get("metrics", {})
#         bbox = metrics.get("shelf_fridge_bbox")
#         conf = metrics.get("shelf_fridge_conf")
#         cov = metrics.get("shelf_fridge_coverage_pct")

#         with colB:
#             st.subheader("Result")
#             st.metric("ACCEPT", "✅ YES" if data.get("accept") else "❌ NO")
#             st.write("**Reasons:**", data.get("reasons", []))
#             st.write("**Latency (ms):**", data.get("latency_ms"))
#             st.write("**Thresholds used:**")
#             st.json(metrics.get("thresholds_used", params))

#         st.subheader("Visual Debug (BBox Overlay)")
#         bbox_px = to_pixel_bbox(bbox, w, h)
#         label = f"conf={conf}  cov={cov}"
#         st.image(draw_bbox(img_pil, bbox_px, label=label), use_container_width=True)

#         with st.expander("Full Metrics JSON"):
#             st.json(metrics)
# else:
#     st.info("Upload an image and click Validate.")












import io
import json
import requests
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="PoC-1 Batch Validator", layout="wide")

# -------------------------
# Sidebar controls
# -------------------------
st.sidebar.header("API & Threshold Tuning")
API_BASE = st.sidebar.text_input("FastAPI Base URL", "http://localhost:8000")
API_URL = f"{API_BASE.rstrip('/')}/v1/validate"

blur_thr = st.sidebar.slider("Blur threshold (Laplacian var)", 0.0, 500.0, 120.0, 1.0)
dark_thr = st.sidebar.slider("Too dark threshold (mean gray)", 0.0, 120.0, 45.0, 1.0)
bright_thr = st.sidebar.slider("Too bright threshold (mean gray)", 120.0, 255.0, 220.0, 1.0)
min_width = st.sidebar.slider("Min width", 0, 2000, 640, 10)
min_height = st.sidebar.slider("Min height", 0, 2000, 480, 10)
shelf_conf_thr = st.sidebar.slider("Shelf/Fridge YOLO conf", 0.0, 1.0, 0.40, 0.01)
min_coverage_pct = st.sidebar.slider("Min coverage % (bbox/image)", 0.0, 0.80, 0.12, 0.01)

st.sidebar.caption("Raise YOLO conf if random images get boxes. Raise coverage if shelf is too small in frame.")

params = {
    "blur_thr": blur_thr,
    "dark_thr": dark_thr,
    "bright_thr": bright_thr,
    "min_width": min_width,
    "min_height": min_height,
    "shelf_conf_thr": shelf_conf_thr,
    "min_coverage_pct": min_coverage_pct,
}

# -------------------------
# Helpers
# -------------------------
def to_pixel_bbox(bbox, img_w, img_h):
    if bbox is None:
        return None
    x1, y1, x2, y2 = bbox
    # if normalized (defensive)
    if max(x1, y1, x2, y2) <= 1.5:
        x1 *= img_w; x2 *= img_w
        y1 *= img_h; y2 *= img_h
    return [
        max(0, min(img_w - 1, int(x1))),
        max(0, min(img_h - 1, int(y1))),
        max(0, min(img_w - 1, int(x2))),
        max(0, min(img_h - 1, int(y2))),
    ]

def draw_bbox(img_pil: Image.Image, bbox_px, label=""):
    if bbox_px is None:
        return img_pil
    out = img_pil.copy()
    draw = ImageDraw.Draw(out)
    x1, y1, x2, y2 = bbox_px

    # border thickness
    for t in range(3):
        draw.rectangle([x1 - t, y1 - t, x2 + t, y2 + t], outline="red")

    if label:
        # simple label bg
        text_w = max(110, len(label) * 7)
        draw.rectangle([x1, max(0, y1 - 22), x1 + text_w, y1], fill="red")
        draw.text((x1 + 4, max(0, y1 - 18)), label, fill="white")
    return out

def call_api(file_name: str, file_bytes: bytes, mime: str):
    files = {"file": (file_name, file_bytes, mime)}
    r = requests.post(API_URL, params=params, files=files, timeout=60)
    return r

def flatten_metrics(metrics: dict):
    """Flatten nested dicts (like thresholds_used) into top-level columns."""
    flat = {}
    for k, v in (metrics or {}).items():
        if isinstance(v, dict):
            for kk, vv in v.items():
                flat[f"{k}.{kk}"] = vv
        else:
            flat[k] = v
    return flat

# -------------------------
# UI
# -------------------------
st.title("PoC-1 Batch / Gallery Validator + CSV Export")

mode = st.radio("Mode", ["Single Image", "Batch (Multiple Images)"], horizontal=True)

if mode == "Single Image":
    uploaded = st.file_uploader("Upload an image (jpg/png)", type=["jpg", "jpeg", "png"])
    if uploaded:
        img_bytes = uploaded.read()
        img_pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        w, h = img_pil.size

        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Input")
            st.image(img_pil, use_container_width=True)

        if st.button("Validate"):
            with st.spinner("Calling FastAPI..."):
                resp = call_api(uploaded.name, img_bytes, uploaded.type)

            if resp.status_code != 200:
                st.error(f"API Error {resp.status_code}: {resp.text}")
                st.stop()

            data = resp.json()
            metrics = data.get("metrics", {})

            bbox = metrics.get("shelf_fridge_bbox")
            conf = metrics.get("shelf_fridge_conf")
            cov = metrics.get("shelf_fridge_coverage_pct")

            with col2:
                st.subheader("Result")
                st.metric("ACCEPT", "✅ YES" if data.get("accept") else "❌ NO")
                st.write("**Reasons:**", data.get("reasons", []))
                st.write("**Latency (ms):**", data.get("latency_ms"))
                st.write("**Thresholds:**")
                st.json(metrics.get("thresholds_used", params))

            st.subheader("Visual Debug (BBox Overlay)")
            bbox_px = to_pixel_bbox(bbox, w, h)
            label = f"conf={conf}  cov={cov}"
            st.image(draw_bbox(img_pil, bbox_px, label=label), use_container_width=True)

            with st.expander("Full Response JSON"):
                st.json(data)
    else:
        st.info("Upload an image to start.")

else:
    uploads = st.file_uploader(
        "Upload multiple images (jpg/png)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    colA, colB = st.columns([1, 1])

    with colA:
        st.subheader("Batch Controls")
        run = st.button("Run Batch Validation")
        show_gallery = st.checkbox("Show Gallery", value=True)
        thumbs_per_row = st.slider("Thumbnails per row", 2, 6, 4, 1)
        only_failures = st.checkbox("Show only rejected in gallery", value=False)

    results = []
    overlays = {}  # filename -> overlay image bytes (png) for gallery

    if uploads and run:
        with st.spinner(f"Validating {len(uploads)} images..."):
            progress = st.progress(0)
            for i, up in enumerate(uploads, start=1):
                b = up.read()
                try:
                    img_pil = Image.open(io.BytesIO(b)).convert("RGB")
                except Exception:
                    results.append({
                        "filename": up.name,
                        "accept": False,
                        "reasons": "invalid_image",
                        "latency_ms": None,
                    })
                    progress.progress(i / len(uploads))
                    continue

                w, h = img_pil.size
                resp = call_api(up.name, b, up.type)

                if resp.status_code != 200:
                    results.append({
                        "filename": up.name,
                        "accept": False,
                        "reasons": f"api_error_{resp.status_code}",
                        "latency_ms": None,
                        "api_error_body": resp.text[:500],
                    })
                    progress.progress(i / len(uploads))
                    continue

                data = resp.json()
                metrics = data.get("metrics", {})
                flat = flatten_metrics(metrics)

                # overlay image
                bbox = metrics.get("shelf_fridge_bbox")
                conf = metrics.get("shelf_fridge_conf")
                cov = metrics.get("shelf_fridge_coverage_pct")
                bbox_px = to_pixel_bbox(bbox, w, h)
                label = f"conf={conf} cov={cov}"
                overlay = draw_bbox(img_pil, bbox_px, label=label)
                buf = io.BytesIO()
                overlay.save(buf, format="PNG")
                overlays[up.name] = buf.getvalue()

                results.append({
                    "filename": up.name,
                    "accept": bool(data.get("accept")),
                    "reasons": ",".join(data.get("reasons", [])),
                    "latency_ms": data.get("latency_ms"),
                    "width": w,
                    "height": h,
                    **flat,
                })

                progress.progress(i / len(uploads))

        df = pd.DataFrame(results)

        # Summary
        total = len(df)
        accepted = int(df["accept"].sum()) if "accept" in df else 0
        rejected = total - accepted

        with colB:
            st.subheader("Batch Summary")
            c1, c2, c3 = st.columns(3)
            c1.metric("Total", total)
            c2.metric("Accepted", accepted)
            c3.metric("Rejected", rejected)

            # Reasons breakdown
            if "reasons" in df.columns:
                reason_series = df["reasons"].fillna("")
                exploded = reason_series.str.split(",", expand=False).explode()
                exploded = exploded[exploded != ""]
                if len(exploded) > 0:
                    reason_counts = exploded.value_counts().reset_index()
                    reason_counts.columns = ["reason", "count"]
                    st.write("**Top rejection reasons**")
                    st.dataframe(reason_counts, use_container_width=True)
                else:
                    st.write("No reasons found (all accepted or missing).")

        st.subheader("Results Table")
        st.dataframe(df, use_container_width=True)

        # CSV download
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download CSV report",
            data=csv_bytes,
            file_name="poc1_validation_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        # Gallery
        if show_gallery:
            st.subheader("Gallery (BBox Overlay)")
            df_gallery = df.copy()
            if only_failures:
                df_gallery = df_gallery[df_gallery["accept"] == False]

            names = df_gallery["filename"].tolist()
            if not names:
                st.info("No images to show (filters removed all).")
            else:
                rows = [names[i:i+thumbs_per_row] for i in range(0, len(names), thumbs_per_row)]
                for row in rows:
                    cols = st.columns(len(row))
                    for j, name in enumerate(row):
                        with cols[j]:
                            st.image(overlays.get(name), caption=name, use_container_width=True)
                            r = df_gallery[df_gallery["filename"] == name].iloc[0]
                            badge = "✅ ACCEPT" if r["accept"] else "❌ REJECT"
                            st.write(badge)
                            st.caption(f"reasons: {r.get('reasons','')}")
                            st.caption(f"latency_ms: {r.get('latency_ms','')}")
    else:
        st.info("Upload multiple images, set filters, then click **Run Batch Validation**.")
