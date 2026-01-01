from fastapi import FastAPI, HTTPException, Depends
from app.routers.predict import router as api_router
from app.schemas.request_response import PredictionRequest, PredictionResponse
from app.models.model import predict
from app.core.auth.verify_key import verify_auth_key
# import logging.config
# import tomllib

# with open("logging.toml", "rb") as f:
#     logging.config.dictConfig(tomllib.load(f))

app = FastAPI(title="dost-vi-dss-ml-service", version="0.1.1")
app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Service is alive!"}


@app.post("/predict", response_model=PredictionResponse)
def make_prediction(request: PredictionRequest, _: str = Depends(verify_auth_key)):
    try:
        result = predict(request.data)
        return PredictionResponse(prediction=result)
    except Exception:
        raise HTTPException(status_code=500, detail="Prediction failed")
