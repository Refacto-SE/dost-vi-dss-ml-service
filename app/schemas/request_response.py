# sample schema
from pydantic import BaseModel
from typing import List


class PredictionRequest(BaseModel):
    data: List[float]


class PredictionResponse(BaseModel):
    prediction: float
