from pathlib import Path

import cv2
import numpy as np


def _read_image(image_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError("The uploaded file is not a readable image.")
    return image


def resize_image(image, max_dimension=1800):
    height, width = image.shape[:2]
    largest = max(height, width)
    if largest <= max_dimension:
        return image
    scale = max_dimension / float(largest)
    return cv2.resize(image, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)


def improve_contrast(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


def remove_noise(image):
    return cv2.fastNlMeansDenoising(image, None, h=10, templateWindowSize=7, searchWindowSize=21)


def preprocess_image(image_path):
    image = resize_image(_read_image(Path(image_path)))
    contrasted = improve_contrast(image)
    denoised = remove_noise(contrasted)
    return cv2.cvtColor(denoised, cv2.COLOR_GRAY2RGB)

