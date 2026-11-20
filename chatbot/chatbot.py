from chatbot.retrieval import answer_from_record, resolve_medicine
from chatbot.safety import SAFETY_NOTICE, is_treatment_request, safe_refusal


def generate_response(question, medicine_id=None):
    question = str(question or "").strip()
    if not question:
        return "Please enter a question."
    normalized = question.lower().strip(" .!?")
    if normalized in {"hi", "hello", "hey", "good morning", "good afternoon"}:
        return "Hello! I can explain information listed in an Aushadhi medicine record. " + SAFETY_NOTICE
    if is_treatment_request(question):
        return safe_refusal()

    medicine = resolve_medicine(question, medicine_id)
    if not medicine:
        return (
            "I couldn’t identify one medicine record for that question. Select a medicine first "
            "or include its exact brand or generic name. I can only answer from available records. "
            + SAFETY_NOTICE
        )
    answer = answer_from_record(question, medicine)
    if not answer:
        answer = "That detail is not available in this medicine record."
    return f"{answer}\n\n{SAFETY_NOTICE}"

