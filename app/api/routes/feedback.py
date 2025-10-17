from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...db.session import get_db
from ...db.models import Feedback, Prediction, User
from ..schemas import FeedbackCreate

router = APIRouter(prefix="/feedback", tags=["feedback"])  # /api/feedback


@router.post("/")
def submit_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    prediction = db.query(Prediction).filter(Prediction.id == payload.prediction_id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")

    feedback = Feedback(
        prediction_id=payload.prediction_id,
        is_correct=payload.is_correct,
        true_label=payload.true_label,
        notes=payload.notes,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return {"id": feedback.id, "status": "received"}
