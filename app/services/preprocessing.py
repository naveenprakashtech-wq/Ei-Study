from typing import Tuple
import numpy as np
import pydicom
from PIL import Image
import cv2
import os


def is_dicom(path: str) -> bool:
    try:
        with open(path, 'rb') as f:
            prefix = f.read(132)
            return prefix[-4:] == b'DICM'
    except Exception:
        return False


def load_image_any(path: str) -> np.ndarray:
    if is_dicom(path):
        ds = pydicom.dcmread(path)
        pixel_array = ds.pixel_array.astype(np.float32)
        pixel_array = normalize_image(pixel_array)
        return pixel_array
    # fallback to standard image
    image = Image.open(path).convert('L')
    arr = np.array(image).astype(np.float32)
    arr = normalize_image(arr)
    return arr


def normalize_image(arr: np.ndarray) -> np.ndarray:
    arr = np.nan_to_num(arr)
    if arr.max() == arr.min():
        return np.zeros_like(arr)
    arr = (arr - arr.min()) / (arr.max() - arr.min())
    return arr


def to_model_input(arr: np.ndarray, size: Tuple[int, int] = (224, 224)) -> np.ndarray:
    img = (arr * 255).astype(np.uint8)
    img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    img = np.stack([img, img, img], axis=0).astype(np.float32) / 255.0
    return img
