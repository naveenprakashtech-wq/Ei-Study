from typing import Tuple, Any
import numpy as np
from .preprocessing import to_model_input
from ..core.config import settings
import os


class InferenceService:
    def __init__(self):
        # Placeholder for real model loading; keep lightweight
        self.model_name = settings.MODEL_PATH or "dummy-resnet"

    def predict(self, arr: np.ndarray, source_path: str) -> Tuple[float, Any, str | None]:
        # Deterministic pseudo-score based on image intensity distribution
        model_input = to_model_input(arr)
        mean_intensity = float(model_input.mean())
        std_intensity = float(model_input.std())
        anomaly_score = min(1.0, max(0.0, std_intensity * 2.0))
        result = {
            "model": self.model_name,
            "mean": mean_intensity,
            "std": std_intensity,
            "explanation": "Higher variance indicates potential anomalies (placeholder)",
        }
        heatmap_path = None
        try:
            heatmap_path = self._save_simple_heatmap(arr, source_path)
        except Exception:
            heatmap_path = None
        # Convert absolute path to public URL under /results if possible
        public_heatmap = None
        if heatmap_path and heatmap_path.startswith(settings.STORAGE_RESULTS_DIR):
            # Trim storage root from path and prefix with /results
            rel = heatmap_path[len(settings.STORAGE_RESULTS_DIR):].lstrip("/")
            public_heatmap = f"/results/{rel}"
        return anomaly_score, result, public_heatmap or heatmap_path

    def _save_simple_heatmap(self, arr: np.ndarray, source_path: str) -> str:
        import cv2
        from pathlib import Path
        arr_norm = (arr * 255).astype(np.uint8)
        heat = cv2.applyColorMap(arr_norm, cv2.COLORMAP_JET)
        out_dir = Path(settings.STORAGE_RESULTS_DIR)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / (Path(source_path).stem + "_heatmap.jpg")
        cv2.imwrite(str(out_path), heat)
        return str(out_path)
