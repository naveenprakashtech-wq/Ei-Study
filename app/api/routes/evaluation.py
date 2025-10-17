from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ...db.session import get_db
from ...db.models import Prediction, Feedback
from sklearn.metrics import roc_auc_score
from typing import List

router = APIRouter(prefix="/evaluation", tags=["evaluation"])  # /api/evaluation


@router.get("/metrics")
def evaluation_metrics(db: Session = Depends(get_db)):
    # Using feedback as ground truth when available
    preds = db.query(Prediction).all()
    y_true: List[int] = []
    y_score: List[float] = []
    for p in preds:
        fb = (
            db.query(Feedback)
            .filter(Feedback.prediction_id == p.id)
            .filter(Feedback.is_correct.isnot(None))
            .order_by(Feedback.created_at.desc())
            .first()
        )
        if fb and fb.true_label is not None:
            # Assume binary true_label 'positive'/'negative'
            y_true.append(1 if fb.true_label.lower() in {"pos", "positive", "1", "abnormal"} else 0)
            y_score.append(float(p.anomaly_score))
    if len(set(y_true)) < 2:
        return {"message": "Not enough labeled data for AUC", "n": len(y_true)}

    auc = roc_auc_score(y_true, y_score)
    return {"auc": auc, "n": len(y_true)}
