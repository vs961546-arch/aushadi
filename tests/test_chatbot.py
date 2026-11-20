from chatbot import chatbot
from chatbot.safety import is_treatment_request


RECORD = {
    "medicine_id": 5,
    "brand_name": "Example Record",
    "generic_name": "Example ingredient",
    "composition": None,
    "strength": "10 mg",
    "dosage_form": None,
    "manufacturer": None,
    "uses": None,
    "warnings": None,
    "precautions": None,
}


def test_greeting_does_not_require_medicine_database():
    assert "Hello" in chatbot.generate_response("hello")


def test_response_only_uses_available_record_fields(monkeypatch):
    monkeypatch.setattr(chatbot, "resolve_medicine", lambda *_args, **_kwargs: RECORD)
    response = chatbot.generate_response("What is its generic name?")
    assert "Example ingredient" in response
    assert "doctor or pharmacist" in response
    missing = chatbot.generate_response("What warnings are listed?")
    assert "not available" in missing


def test_treatment_request_is_refused_before_retrieval(monkeypatch):
    def should_not_retrieve(*_args, **_kwargs):
        raise AssertionError("Unsafe treatment question should not retrieve a medicine record")
    monkeypatch.setattr(chatbot, "resolve_medicine", should_not_retrieve)
    response = chatbot.generate_response("Should I take this medicine?")
    assert "can’t recommend" in response
    assert is_treatment_request("How much should I take?")


def test_strength_definition_is_not_dose_advice(monkeypatch):
    monkeypatch.setattr(chatbot, "resolve_medicine", lambda *_args, **_kwargs: RECORD)
    response = chatbot.generate_response("What does this medicine's strength mean?")
    assert "amount of active ingredient" in response
    assert "not personal dosing advice" in response


def test_long_brand_name_resolves_from_question(monkeypatch):
    record = dict(RECORD, brand_name="Human Insulatard 40IU/ml Suspension for Injection", price="133.93")
    monkeypatch.setattr("chatbot.retrieval.repository.find_medicine_by_name", lambda _term: [record])
    response = chatbot.generate_response("What is the price of Human Insulatard?")
    assert "not identify" not in response
    assert "133.93" in response
