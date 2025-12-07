from fastapi import APIRouter
from app.schemas.request_response import PredictionRequest, PredictionResponse
from app.models.model import predict

router = APIRouter()


@router.post("/predict", response_model=PredictionResponse)
def make_prediction(request: PredictionRequest):
    # Calls the simple ML prediction function
    result = predict(request.data)
    return PredictionResponse(prediction=result)
