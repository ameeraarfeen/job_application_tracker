from sqlalchemy import Column, Integer, String
from app.core.database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    salary = Column(Integer, nullable=True)
    status = Column(String, default="saved")
    location = Column(String, nullable=True)
    job_url = Column(String, nullable=True)
    notes = Column(String, nullable=True)