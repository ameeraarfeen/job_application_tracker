from fastapi import FastAPI
from app.models.application import Application
from app.core.database import engine, Base
from app.routes.applications import router as applications_router

app = FastAPI(title="Capstone - Job Application Tracker")
app.include_router(applications_router)

# Create database tables if they do not already exist.
Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "Capstone API is running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
