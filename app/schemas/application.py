from pydantic import BaseModel
from typing import Literal

class ApplicationCreate(BaseModel):
    company: str
    role: str
    salary: int | None = None
    status: str = "saved"
    location: str | None = None
    job_url: str | None = None
    notes: str | None = None

class ApplicationStatusUpdate(BaseModel):
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"]