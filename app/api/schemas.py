from pydantic import BaseModel, EmailStr
from typing import Optional, Any


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserOut(UserBase):
    id: int
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int


class FeedbackCreate(BaseModel):
    prediction_id: int
    is_correct: Optional[bool] = None
    true_label: Optional[str] = None
    notes: Optional[str] = None


class InferenceResult(BaseModel):
    prediction_id: int
    filename: str
    modality: Optional[str] = None
    anomaly_score: float
    result: Any
    heatmap_path: Optional[str] = None
