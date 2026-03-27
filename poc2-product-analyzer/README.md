# PoC-2: Product Detection on Shelf / Fridge Images

## Objective
PoC-2 detects whether the company’s products are present in a shelf or fridge image and returns their locations.

This service is designed to run **only on images that have already passed PoC-1 (Real-Time Image Gate)**.

---

## What this PoC does
- Detects product instances using a YOLOv8n object detection model
- Returns bounding boxes and confidence scores for each detected product
- Determines overall product presence in the image
- Produces explainable, auditable outputs suitable for analytics and reporting

---

## Architecture Position
