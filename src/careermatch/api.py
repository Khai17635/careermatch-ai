"""Loopback REST interface. No document persistence."""

from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import FastAPI, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .analysis import Language, analyze, compare, report
from .documents import MAX_BYTES, MAX_CHARS, parse
from .engine import Job, Method, rank

app = FastAPI(
    title="CareerMatch AI",
    version="1.0.0",
    description="Local heuristic skill comparison. Scores are neither hiring probabilities nor official ATS scores.",
)
Text = Annotated[str, Field(min_length=1, max_length=MAX_CHARS)]


@app.middleware("http")
async def private_response(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


class Document(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resume: Text
    lang: Language = "en"


class Opening(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: Text

    def job(self) -> Job:
        return Job(self.title, self.description)


class Target(Document):
    job: Opening
    method: Method = "hybrid"
    hours: int = Field(5, ge=1, le=40)


class Revision(Target):
    second: Text


class Search(Document):
    jobs: list[Opening] = Field(min_length=1, max_length=50)
    method: Method = "hybrid"


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse({"detail": "Invalid input. Check field types, lengths and method."}, 422)


@app.exception_handler(ValueError)
async def invalid_document(request: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(
        {"detail": "Unreadable document or empty text. Check size and format."}, 422
    )


@app.exception_handler(RuntimeError)
async def model_error(request: Request, exc: RuntimeError) -> JSONResponse:
    return JSONResponse({"detail": "Local inference unavailable. Check the optional model."}, 503)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/parse")
def upload(file: UploadFile) -> dict:
    """Extract text from a resume or job description up to 5 MiB."""
    return {"text": parse(file.filename or "", file.file.read(MAX_BYTES + 1))}


@app.post("/analyze")
def analyze_resume(data: Document) -> dict:
    """Extract original sections, canonical skills and evidence checks."""
    return analyze(data.resume, data.lang)


@app.post("/match")
def match(data: Target) -> dict:
    """Generate an exportable match, skill gaps and learning plan."""
    return report(data.resume, data.job.job(), data.method, data.hours, data.lang)


@app.post("/rank")
def recommendations(data: Search) -> list[dict]:
    """Rank up to 50 openings with stable ordering for ties."""
    return [
        item.export() for item in rank(data.resume, [job.job() for job in data.jobs], data.method)
    ]


@app.post("/compare")
def comparison(data: Revision) -> dict:
    return compare(data.resume, data.second, data.job.job(), data.method)
