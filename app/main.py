from fastapi import FastAPI
from .database import engine
from . import models
from .routers import auth, tnp_admin, student , jobs , tests # Added tests here

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Placement Platform API", version="1.0")

app.include_router(auth.router)
app.include_router(tnp_admin.router)
app.include_router(student.router)
app.include_router(jobs.router)
app.include_router(tests.router)

@app.get("/")
def health_check():
    return {"status": "success", "message": "API is online"}