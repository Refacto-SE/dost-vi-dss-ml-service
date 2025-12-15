from fastapi import FastAPI, HTTPException, Depends
from app.schemas.request_response import PredictionRequest, PredictionResponse
from app.models.model import predict
from app.core.auth.verify_key import verify_auth_key

app = FastAPI(title="DOST-VI ML Service", version="0.1.0")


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
