from fastapi import FastAPI, File, UploadFile, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import io
import csv

# ── Create the app ──────────────────────────────────────────
app = FastAPI()

# ── CORS: Allow POST requests from any website ──────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Any origin
    allow_methods=["POST"],   # Only POST
    allow_headers=["*"],
)

# ── Constants ────────────────────────────────────────────────
VALID_TOKEN       = "w15c8ttfg22bsuci"
ALLOWED_EXTENSIONS = {".csv", ".json", ".txt"}
MAX_SIZE_BYTES    = 84 * 1024   # 84 KB = 84 × 1024 bytes = 86016


# ── The Upload Endpoint ──────────────────────────────────────
@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    x_upload_token_6201: str = Header(None)   # reads "X-Upload-Token-6201" header
):

    # ── GUARD 1: Authentication ──────────────────────────────
    if x_upload_token_6201 != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized: bad or missing token")

    # ── GUARD 2: File extension ──────────────────────────────
    filename  = file.filename or ""
    ext       = ("." + filename.rsplit(".", 1)[-1].lower()) if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Bad Request: '{ext}' not allowed")

    # ── Read raw bytes ────────────────────────────────────────
    content = await file.read()

    # ── GUARD 3: File size ───────────────────────────────────
    if len(content) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Payload Too Large: exceeds 84 KB")

    # ── CSV Analysis (only for .csv files) ───────────────────
    if ext == ".csv":
        text    = content.decode("utf-8")
        reader  = csv.DictReader(io.StringIO(text))
        rows    = list(reader)
        columns = list(reader.fieldnames or [])

        total_value     = sum(float(row["value"]) for row in rows)
        category_counts = {}
        for row in rows:
            cat = row["category"]
            category_counts[cat] = category_counts.get(cat, 0) + 1

        return {
            "email":          "23f2004613@ds.study.iitm.ac.in",  # 👈 CHANGE TO YOUR EMAIL
            "filename":       filename,
            "rows":           len(rows),
            "columns":        columns,
            "totalValue":     int(total_value),
            "categoryCounts": category_counts
        }

    # For .json / .txt — just confirm acceptance
    return {"filename": filename, "message": "File accepted"}
