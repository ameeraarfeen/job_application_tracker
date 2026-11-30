from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=150)
    salary: int | None = Field(default=None, ge=0)
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"] = "saved"
    location: str | None = Field(default=None, max_length=100)
    job_url: HttpUrl | None = None
    notes: str | None = Field(default=None, max_length=1000)

class ApplicationStatusUpdate(BaseModel):
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"]

class ApplicationUpdate(BaseModel):
    company: str | None = None
    role: str | None = None
    salary: int | None = None
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"] | None = None
    location: str | None = None
    job_url: str | None = None
    notes: str | None = None