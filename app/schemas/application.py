from pydantic import BaseModel, Field, HttpUrl, field_validator
from typing import Literal

class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=150)
    salary: int | None = Field(default=None, ge=0)
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"] = "saved"
    location: str | None = Field(default=None, max_length=100)
    job_url: HttpUrl | None = None
    notes: str | None = Field(default=None, max_length=1000)

    @field_validator("company", "role", mode="before")
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

class ApplicationStatusUpdate(BaseModel):
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"]

class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=100)
    role: str | None = Field(default=None, min_length=1, max_length=150)
    salary: int | None = Field(default=None, ge=0)
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"] | None = None
    location: str | None = Field(default=None, max_length=100)
    job_url: HttpUrl | None = None
    notes: str | None = Field(default=None, max_length=1000)

    @field_validator("company", "role", mode="before")
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value