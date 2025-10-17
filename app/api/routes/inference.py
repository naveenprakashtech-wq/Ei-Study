from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from ...db.session import get_db
from ...db.models import Prediction
from ...services.preprocessing import load_image_any
from ...services.inference import InferenceService
from ..schemas import InferenceResult
from ...core.config import settings
import os

router = APIRouter(prefix="/inference", tags=["inference"])  # /api/inference


@router.post("/analyze", response_model=InferenceResult)
async def analyze_image(
    file: UploadFile = File(...),
    modality: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    try:
        contents = await file.read()
        saved_path = os.path.join(settings.STORAGE_UPLOAD_DIR, file.filename)
        with open(saved_path, "wb") as f:
            f.write(contents)

        image_array = load_image_any(saved_path)
        service = InferenceService()
        score, result, heatmap_path = service.predict(image_array, saved_path)

        prediction = Prediction(
            filename=file.filename,
            modality=modality,
            result_json=result,
            anomaly_score=score,
            heatmap_path=heatmap_path,
        )
        db.add(prediction)
        db.commit()
        db.refresh(prediction)

        return InferenceResult(
            prediction_id=prediction.id,
            filename=prediction.filename,
            modality=prediction.modality,
            anomaly_score=prediction.anomaly_score,
            result=prediction.result_json,
            heatmap_path=prediction.heatmap_path,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
