import io
import requests
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw

st.set_page_config(page_title="PoC-2 Product Detector", layout="wide")

# -------------------------
# Sidebar controls
# -------------------------
st.sidebar.header("PoC-2 API & Threshold Tuning")
API_BASE = st.sidebar.text_input("FastAPI Base URL", "http://localhost:8001")
API_URL = f"{API_BASE.rstrip('/')}/v2/analyze"

conf_thr = st.sidebar.slider("Confidence threshold", 0.0, 1.0, 0.50, 0.01)
iou_thr = st.sidebar.slider("IoU threshold", 0.0, 1.0, 0.50, 0.01)

params = {"conf_thr": conf_thr, "iou_thr": iou_thr}

st.sidebar.caption("Tip: Increase confidence threshold if false positives show up.")

# -------------------------
# Helpers
# -------------------------
def draw_boxes(img_pil: Image.Image, detections):
    out = img_pil.copy()
    draw = ImageDraw.Draw(out)

    for det in detections:
        bbox = det.get("bbox")
        conf = det.get("conf")
        cls = det.get("cls", "product")
        if not bbox:
            continue

        x1, y1, x2, y2 = bbox
        # thickness
        for t in range(3):
            draw.rectangle([x1 - t, y1 - t, x2 + t, y2 + t], outline="red")

        label = f"{cls} {conf:.2f}" if conf is not None else f"{cls}"
        # label bg
        text_w = max(120, len(label) * 7)
        draw.rectangle([x1, max(0, y1 - 22), x1 + text_w, y1], fill="red")
        draw.text((x1 + 4, max(0, y1 - 18)), label, fill="white")

    return out

def call_api(file_name: str, file_bytes: bytes, mime: str):
    files = {"file": (file_name, file_bytes, mime)}
    r = requests.post(API_URL, params=params, files=files, timeout=60)
    return r

def flatten_metrics(metrics: dict):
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
st.title("PoC-2: Product Detection (Visual Debug + Batch + CSV)")

mode = st.radio("Mode", ["Single Image", "Batch (Multiple Images)"], horizontal=True)

if mode == "Single Image":
    uploaded = st.file_uploader("Upload an image (jpg/png)", type=["jpg", "jpeg", "png"])
    if uploaded:
        img_bytes = uploaded.read()
        img_pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")

        col1, col2 = st.columns([1, 1])
        with col1:
            st.subheader("Input")
            st.image(img_pil, use_container_width=True)

        if st.button("Analyze"):
            with st.spinner("Calling FastAPI..."):
                resp = call_api(uploaded.name, img_bytes, uploaded.type)

            if resp.status_code != 200:
                st.error(f"API Error {resp.status_code}: {resp.text}")
                st.stop()

            data = resp.json()
            dets = data.get("detections", [])
            metrics = data.get("metrics", {})

            with col2:
                st.subheader("Result")
                st.metric("PRESENT", "✅ YES" if data.get("present") else "❌ NO")
                st.metric("MAX CONF", data.get("confidence"))
                st.write("**Detections:**", len(dets))
                st.write("**Latency (ms):**", data.get("latency_ms"))
                st.write("**Thresholds used:**")
                st.json(metrics.get("thresholds_used", params))

            st.subheader("Visual Debug (BBox Overlay)")
            st.image(draw_boxes(img_pil, dets), use_container_width=True)

            with st.expander("Detections JSON"):
                st.json(dets)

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
        run = st.button("Run Batch Analysis")
        show_gallery = st.checkbox("Show Gallery", value=True)
        thumbs_per_row = st.slider("Thumbnails per row", 2, 6, 4, 1)
        only_present = st.checkbox("Show only PRESENT images", value=False)

    results = []
    overlays = {}  # filename -> png bytes

    if uploads and run:
        with st.spinner(f"Analyzing {len(uploads)} images..."):
            progress = st.progress(0)
            for i, up in enumerate(uploads, start=1):
                b = up.read()
                try:
                    img_pil = Image.open(io.BytesIO(b)).convert("RGB")
                except Exception:
                    results.append({
                        "filename": up.name,
                        "present": False,
                        "confidence": None,
                        "num_detections": 0,
                        "latency_ms": None,
                        "error": "invalid_image",
                    })
                    progress.progress(i / len(uploads))
                    continue

                resp = call_api(up.name, b, up.type)
                if resp.status_code != 200:
                    results.append({
                        "filename": up.name,
                        "present": False,
                        "confidence": None,
                        "num_detections": 0,
                        "latency_ms": None,
                        "error": f"api_error_{resp.status_code}",
                        "api_error_body": resp.text[:500],
                    })
                    progress.progress(i / len(uploads))
                    continue

                data = resp.json()
                dets = data.get("detections", [])
                metrics = data.get("metrics", {})
                flat = flatten_metrics(metrics)

                # overlay
                overlay = draw_boxes(img_pil, dets)
                buf = io.BytesIO()
                overlay.save(buf, format="PNG")
                overlays[up.name] = buf.getvalue()

                results.append({
                    "filename": up.name,
                    "present": bool(data.get("present")),
                    "confidence": data.get("confidence"),
                    "num_detections": len(dets),
                    "latency_ms": data.get("latency_ms"),
                    **flat,
                })

                progress.progress(i / len(uploads))

        df = pd.DataFrame(results)

        with colB:
            st.subheader("Batch Summary")
            total = len(df)
            present_ct = int(df["present"].sum()) if "present" in df else 0
            absent_ct = total - present_ct
            c1, c2, c3 = st.columns(3)
            c1.metric("Total", total)
            c2.metric("Present", present_ct)
            c3.metric("Absent", absent_ct)

        st.subheader("Results Table")
        st.dataframe(df, use_container_width=True)

        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download CSV report",
            data=csv_bytes,
            file_name="poc2_product_detection_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        if show_gallery:
            st.subheader("Gallery (BBox Overlay)")
            df_gallery = df.copy()
            if only_present:
                df_gallery = df_gallery[df_gallery["present"] == True]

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
                            badge = "✅ PRESENT" if r["present"] else "❌ ABSENT"
                            st.write(badge)
                            st.caption(f"conf: {r.get('confidence')}")
                            st.caption(f"dets: {r.get('num_detections')}")
                            st.caption(f"latency_ms: {r.get('latency_ms')}")
    else:
        st.info("Upload images and click **Run Batch Analysis**.")
