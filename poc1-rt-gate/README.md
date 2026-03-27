# PoC1 Real-Time Image Gate

FastAPI service that validates whether a shelf image is usable based on:
- blur (Laplacian variance)
- brightness (mean luminance)
- minimum resolution

## Run locally
pip install -r requirements.txt
uvicorn app.main:app --reload

## Docker
docker build -t poc1-rt-gate .
docker run -p 8000:8000 poc1-rt-gate

## API
GET /health
POST /v1/validate (multipart form-data: file)
