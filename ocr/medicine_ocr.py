import re
from functools import lru_cache

from ocr.preprocessing import preprocess_image


@lru_cache(maxsize=1)
def initialize_reader():
    import easyocr

    return easyocr.Reader(["en"], gpu=False, verbose=False)


def extract_text(image_path):
    image = preprocess_image(image_path)
    results = initialize_reader().readtext(image, detail=1, paragraph=False)
    lines = []
    for _bounds, text, confidence in results:
        cleaned = clean_extracted_text(text)
        if cleaned:
            lines.append({"text": cleaned, "confidence": round(float(confidence), 4)})
    return {
        "text": "\n".join(line["text"] for line in lines),
        "lines": lines,
    }


def clean_extracted_text(text):
    value = re.sub(r"[^\w\s.%/+()-]", " ", str(text or ""), flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()


def extract_candidate_names(text):
    lines = [clean_extracted_text(line) for line in str(text or "").splitlines()]
    lines = [line for line in lines if line and len(line) >= 3]
    return lines

