"""
POST /retrain router.

Endpoint flow:
  1. Validate payload via Pydantic (schema enforces all required fields and label values).
  2. For each record, embed raw aspect texts via the BERT pipeline.
  3. Flatten records → CSV rows (org features + embeddings + target_* labels).
  4. Append rows to train.csv (creates file with headers on first call).
  5. Trigger `poetry run train` via asyncio subprocess, await completion.
  6. Return success/failure with row count and subprocess output.
"""

import logging

from fastapi import APIRouter, HTTPException

from app.modules.retrain.schemas import RetrainRequest, RetrainResponse
from app.modules.retrain import service as retrain_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/retrain", response_model=RetrainResponse)
async def retrain(request: RetrainRequest) -> RetrainResponse:
    """
    Append labeled records to train.csv and trigger a full model re-train.

    Raw aspect texts are embedded internally via the BERT pipeline
    """
    # Step 1–4: Embed + flatten + append to train.csv
    try:
        rows_appended = retrain_service.append_to_csv(
            request.records,
            retrain_service.TRAIN_CSV_PATH,
        )
    except Exception as exc:
        logger.exception("Failed to append records to train.csv")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to write training data: {exc}",
        )

    # Step 5: Trigger training subprocess
    try:
        process = await retrain_service.trigger_training(retrain_service.PROJECT_ROOT)
        stdout_bytes, stderr_bytes = await process.communicate()
        stdout = stdout_bytes.decode(errors="replace") if stdout_bytes else None
        stderr = stderr_bytes.decode(errors="replace") if stderr_bytes else None
        success = process.returncode == 0
    except Exception as exc:
        logger.exception("Failed to launch training subprocess")
        return RetrainResponse(
            success=False,
            rows_appended=rows_appended,
            message=f"Records appended but training failed to start: {exc}",
        )

    return RetrainResponse(
        success=success,
        rows_appended=rows_appended,
        message="Training completed successfully." if success else "Training failed.",
        stdout=stdout or None,
        stderr=stderr or None,
    )
