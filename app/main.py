from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException, Query, Path
from sqlalchemy import func
from typing import Literal

from app.core.database import engine, Base, get_db
from app.models.application import Application
from app.schemas.application import ApplicationCreate, ApplicationStatusUpdate, ApplicationUpdate

app = FastAPI(title="Capstone - Job Application Tracker")

Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Capstone API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/applications")
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db)
):
    data = application.model_dump()
    data["job_url"] = str(data["job_url"]) if data["job_url"] else None
    new_application = Application(**data)

    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    return new_application


@app.get("/applications")
def get_applications(
    status: Literal["saved", "applied", "interview", "offer", "rejected", "withdrawn"] | None = None,
    company: str | None = None,
    sort_by: Literal["salary"] | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Application)

    # Filter by status
    if status:
        query = query.filter(Application.status == status)

    # Filter by company
    if company:
        query = query.filter(Application.company.ilike(f"%{company}%"))

    # Sort by salary
    if sort_by == "salary":
        query = query.order_by(Application.salary.desc())

    # Pagination
    query = query.offset(skip).limit(limit)

    return query.all()

@app.get("/applications/{application_id}")
def get_application(application_id: int=Path(gt=0), db: Session = Depends(get_db)):
    application = db.query(Application).filter(Application.id == application_id).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    return application

@app.patch("/applications/{application_id}/status")
def update_status(
    data: ApplicationStatusUpdate,
    application_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    application.status = data.status

    db.commit()
    db.refresh(application)

    return application

@app.patch("/applications/{application_id}")
def update_application(
    data: ApplicationUpdate,
    application_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    update_data = data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        if key == "job_url" and value is not None:
            value = str(value)
        setattr(application, key, value)

    db.commit()
    db.refresh(application)

    return application

@app.delete("/applications/{application_id}")
def delete_application(application_id: int = Path(gt=0), db: Session = Depends(get_db)):
    application = db.query(Application).filter(
        Application.id == application_id
    ).first()

    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(application)
    db.commit()

    return {"message": "Application deleted successfully"}

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Application.id)).scalar()

    status_counts = (
        db.query(Application.status, func.count(Application.id))
        .group_by(Application.status)
        .all()
    )

    stats = {
        "total_applications": total,
        "saved": 0,
        "applied": 0,
        "interview": 0,
        "offer": 0,
        "rejected": 0,
        "withdrawn": 0
    }

    for status, count in status_counts:
        stats[status] = count

    if total > 0:
        interview_rate = (stats["interview"] / total) * 100
    else:
        interview_rate = 0

    stats["interview_rate"] = round(interview_rate, 2)

    responded = stats["interview"] + stats["offer"] + stats["rejected"]

    sent = total - stats["saved"]

    if sent > 0:
        response_rate = (responded / sent) * 100
    else:
        response_rate = 0

    stats["response_rate"] = round(response_rate, 2)

    return stats