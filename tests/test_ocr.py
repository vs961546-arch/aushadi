import cv2
import numpy as np
import pytest

from ocr.medicine_ocr import clean_extracted_text, extract_candidate_names
from ocr.preprocessing import preprocess_image


def test_text_cleaning_preserves_strength_symbols_and_numbers():
    assert clean_extracted_text("EXAMPLE 500 mg / 5 mL") == "EXAMPLE 500 mg / 5 mL"


def test_candidate_lines_keep_strength_text():
    assert extract_candidate_names("EXAMPLEFEN\n500 mg\nMFG") == [
        "EXAMPLEFEN", "500 mg", "MFG"
    ]


def test_preprocessing_accepts_readable_image_and_rejects_bad_file(tmp_path):
    image_path = tmp_path / "package.png"
    image = np.full((120, 240, 3), 255, dtype=np.uint8)
    cv2.putText(image, "EXAMPLE 500 mg", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    assert cv2.imwrite(str(image_path), image)
    processed = preprocess_image(image_path)
    assert processed.shape == (120, 240, 3)

    bad_path = tmp_path / "not-image.png"
    bad_path.write_text("not an image", encoding="utf-8")
    with pytest.raises(ValueError):
        preprocess_image(bad_path)
