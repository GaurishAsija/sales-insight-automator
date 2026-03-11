from __future__ import annotations

# FastAPI entrypoint for upload validation, analysis orchestration, and email delivery.
import os
import re
import time
from collections import defaultdict, deque

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .ai_service import generate_summary
from .email_service import send_email
from .parser import parse_sales_data

load_dotenv()

app = FastAPI(
    title="Sales Insight Tool API",
    version="1.0.0",
    description="Upload a sales file, calculate core metrics, generate an executive summary, and email the result.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE_BYTES = int(os.getenv("MAX_FILE_SIZE_BYTES", str(5 * 1024 * 1024)))
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "10"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ALLOWED_EXTENSIONS = (".csv", ".xlsx")
# Stores recent request timestamps per client IP for simple in-memory throttling.
request_log: dict[str, deque[float]] = defaultdict(deque)


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}


@app.post("/analyze", summary="Analyze sales file")
async def analyze_sales_file(
    request: Request,
    file: UploadFile = File(...),
    email: str = Form(...),
) -> dict:
    # Reject abusive clients and malformed inputs before doing any expensive work.
    _enforce_rate_limit(request.client.host if request.client else "unknown")
    _validate_email(email)

    if not file.filename:
        raise HTTPException(status_code=400, detail="A file name is required.")

    filename = file.filename.lower()
    if not filename.endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(status_code=400, detail="Only CSV and XLSX files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File is too large. Maximum allowed size is {_format_max_file_size(MAX_FILE_SIZE_BYTES)}.",
        )

    try:
        # Parse the upload, ask Gemini for a summary, then email the final report.
        parsed_data = parse_sales_data(content, file.filename)
        summary = generate_summary(parsed_data)
        email_status = send_email(email, summary)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to process sales file.") from exc

    return {
        "file_name": file.filename,
        "parsed_data": parsed_data,
        "executive_summary": summary,
        "email_status": email_status,
    }


def _validate_email(email: str) -> None:
    if not EMAIL_PATTERN.match(email):
        raise HTTPException(status_code=400, detail="A valid email address is required.")


def _enforce_rate_limit(client_ip: str) -> None:
    now = time.time()
    timestamps = request_log[client_ip]

    # Drop timestamps that are outside the active rate-limit window.
    while timestamps and now - timestamps[0] > RATE_LIMIT_WINDOW_SECONDS:
        timestamps.popleft()

    if len(timestamps) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")

    timestamps.append(now)


def _format_max_file_size(size_in_bytes: int) -> str:
    size_in_mb = size_in_bytes / (1024 * 1024)
    if size_in_mb.is_integer():
        return f"{int(size_in_mb)} MB"
    return f"{size_in_mb:.1f} MB"
