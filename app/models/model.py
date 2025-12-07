import numpy as np


def predict(data: list[float]) -> float:
    arr = np.array(data)
    # Just a dummy example: sum the input values as "prediction"
    return float(np.sum(arr))
