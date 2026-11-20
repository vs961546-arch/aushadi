from database import repository
from database.matching import normalize_text


def resolve_medicine(question, medicine_id=None):
    if medicine_id:
        return repository.get_medicine(medicine_id)
    question_normalized = normalize_text(question)
    if not question_normalized:
        return None
    words = [word for word in question_normalized.split() if len(word) >= 4]
    matching = []
    for term in (words[:8] or [question_normalized]):
        candidates = repository.find_medicine_by_name(term)
        for candidate in candidates:
            brand = normalize_text(candidate.get("brand_name"))
            generic = normalize_text(candidate.get("generic_name"))
            brand_overlap = sum(word in question_normalized.split() for word in brand.split() if len(word) >= 4)
            generic_overlap = sum(word in question_normalized.split() for word in generic.split() if len(word) >= 4)
            if brand_overlap >= 2 or generic_overlap >= 2:
                if candidate["medicine_id"] not in {item["medicine_id"] for item in matching}:
                    matching.append(candidate)
    return matching[0] if len(matching) == 1 else None


def answer_from_record(question, medicine):
    question = normalize_text(question)
    if not medicine:
        return None
    if any(term in question for term in ("generic", "active ingredient")):
        return _listed_value(medicine, "generic_name", "Generic name")
    if any(term in question for term in ("composition", "ingredient", "contains")):
        return _listed_value(medicine, "composition", "Composition")
    if any(term in question for term in ("warning", "risk", "side effect")):
        return _listed_value(medicine, "warnings", "Warnings")
    if any(term in question for term in ("precaution", "caution")):
        return _listed_value(medicine, "precautions", "Precautions")
    if "strength" in question:
        listed = _listed_value(medicine, "strength", "Listed strength")
        if "what does" in question or "meaning" in question or "mean" in question:
            return (
                listed + "\nStrength describes the amount of active ingredient in a unit of the product; "
                "it is not personal dosing advice or instructions for how much to take."
            )
        return listed
    if "dosage form" in question or "form" in question:
        return _listed_value(medicine, "dosage_form", "Dosage form")
    if "manufacturer" in question or "made by" in question:
        return _listed_value(medicine, "manufacturer", "Manufacturer")
    if any(term in question for term in ("price", "cost")):
        value = medicine.get("price")
        return f"Listed price: ₹{value}" if value is not None else "A listed price is not available in this database record."
    if "use" in question or "used for" in question or "purpose" in question:
        return _listed_value(medicine, "uses", "Listed uses")
    if any(term in question for term in ("what is", "tell me", "describe", "medicine")):
        pieces = [
            f"Record: {medicine.get('brand_name') or 'Unnamed medicine'}",
            f"Generic name: {medicine.get('generic_name') or 'Not listed'}",
            f"Strength: {medicine.get('strength') or 'Not listed'}",
            f"Dosage form: {medicine.get('dosage_form') or 'Not listed'}",
        ]
        return "\n".join(pieces)
    return None


def _listed_value(medicine, field, label):
    value = medicine.get(field)
    return f"{label}: {value}" if value else f"{label} are not available in this database record."

