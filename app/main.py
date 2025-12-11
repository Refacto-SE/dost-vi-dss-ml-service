from fastapi import FastAPI
from app.routers.predict import router as api_router

app = FastAPI(title="Minimal ML Service")

app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Service is alive!"}
