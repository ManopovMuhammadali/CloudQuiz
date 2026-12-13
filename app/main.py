"""CloudQuiz: a small cloud-ready online examination service."""
from __future__ import annotations

import socket
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select, text
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .models import Attempt
from .questions import QUESTIONS, public_questions, score_answers


ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "static"
_counter = 0
_counter_lock = threading.Lock()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Compose starts the database first; create_all initializes this small demo schema.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="CloudQuiz API",
    description="A containerized, load-balanced quiz service with persistent PostgreSQL storage.",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.middleware("http")
async def identify_replica(request, call_next):
    global _counter
    with _counter_lock:
        _counter += 1
        current_count = _counter
    response = await call_next(request)
    response.headers["X-CloudQuiz-Instance"] = socket.gethostname()
    response.headers["X-CloudQuiz-Request-Count"] = str(current_count)
    return response


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Container health endpoint; verifies both app process and database connectivity."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as exc:  # health checks should return a controlled failure
        raise HTTPException(status_code=503, detail="database unavailable") from exc


@app.get("/api/questions")
def get_questions():
    return {"questions": public_questions(), "total": len(QUESTIONS)}


class Submission(BaseModel):
    student_name: str = Field(min_length=2, max_length=32)
    answers: dict[str, str]


@app.post("/api/attempts", status_code=201)
def submit_attempt(payload: Submission, db: Session = Depends(get_db)):
    student_name = " ".join(payload.student_name.split())
    if len(student_name) < 2:
        raise HTTPException(status_code=422, detail="Please enter a name with at least 2 characters.")

    valid_ids = {question["id"] for question in QUESTIONS}
    unknown_ids = set(payload.answers) - valid_ids
    if unknown_ids:
        raise HTTPException(status_code=422, detail="Submission contains an unknown question ID.")
    if any(value not in {"A", "B", "C", "D"} for value in payload.answers.values()):
        raise HTTPException(status_code=422, detail="Answers must be A, B, C, or D.")

    score, review = score_answers(payload.answers)
    attempt = Attempt(
        student_name=student_name,
        score=score,
        total=len(QUESTIONS),
        answers=payload.answers,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return {
        "id": attempt.id,
        "student_name": attempt.student_name,
        "score": attempt.score,
        "total": attempt.total,
        "percentage": round(attempt.score / attempt.total * 100),
        "review": review,
        "created_at": attempt.created_at.isoformat() if attempt.created_at else None,
    }


@app.get("/api/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    records = db.execute(
        select(Attempt).order_by(desc(Attempt.score), Attempt.created_at.asc()).limit(10)
    ).scalars().all()
    return {
        "attempts": [
            {
                "id": record.id,
                "student_name": record.student_name,
                "score": record.score,
                "total": record.total,
                "percentage": round(record.score / record.total * 100),
                "created_at": record.created_at.isoformat() if record.created_at else None,
            }
            for record in records
        ]
    }


@app.get("/api/status")
def status(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        total_attempts = db.scalar(select(func.count()).select_from(Attempt)) or 0
        database_status = "connected"
    except Exception:
        total_attempts = None
        database_status = "unavailable"
    return {
        "service": "CloudQuiz",
        "instance": socket.gethostname(),
        "request_count_on_this_instance": _counter,
        "database": database_status,
        "total_attempts": total_attempts,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
