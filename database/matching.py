import re
import unicodedata

from rapidfuzz import fuzz


def normalize_text(text):
    text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _searchable_values(medicine):
    return [
        medicine.get("brand_name") or "",
        medicine.get("generic_name") or "",
        medicine.get("composition") or "",
        medicine.get("strength") or "",
    ]


def exact_match(query, medicine):
    normalized_query = normalize_text(query)
    return bool(normalized_query) and any(
        normalized_query == normalize_text(value) for value in _searchable_values(medicine)
    )


def partial_match(query, medicine):
    normalized_query = normalize_text(query)
    return bool(normalized_query) and any(
        normalized_query in normalize_text(value) or normalize_text(value) in normalized_query
        for value in _searchable_values(medicine) if value
    )


def fuzzy_match(query, medicine):
    normalized_query = normalize_text(query)
    values = [normalize_text(value) for value in _searchable_values(medicine) if value]
    return max((fuzz.WRatio(normalized_query, value) for value in values), default=0)


def rank_candidates(query, medicines, limit=10):
    ranked = []
    query_strength = set(re.findall(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|iu)\b", query.lower()))
    for medicine in medicines:
        fields = _searchable_values(medicine)
        score = 100.0 if exact_match(query, medicine) else (
            88.0 if partial_match(query, medicine) else float(fuzzy_match(query, medicine))
        )
        medicine_strength = set(
            re.findall(r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|iu)\b",
                       str(medicine.get("strength") or "").lower())
        )
        if query_strength and medicine_strength and query_strength.isdisjoint(medicine_strength):
            score = max(0.0, score - 30.0)
        if score >= 35:
            ranked.append((score, medicine))
    ranked.sort(key=lambda item: (-item[0], normalize_text(item[1].get("brand_name"))))
    return [{"medicine": medicine, "match_score": round(score, 1)} for score, medicine in ranked[:limit]]

