from database.matching import exact_match, normalize_text, rank_candidates


MEDICINES = [
    {
        "medicine_id": 1,
        "brand_name": "Northstar Example",
        "generic_name": "Examplefen",
        "strength": "500 mg",
        "composition": "Examplefen",
    },
    {
        "medicine_id": 2,
        "brand_name": "Northstar Example",
        "generic_name": "Examplefen",
        "strength": "850 mg",
        "composition": "Examplefen",
    },
]


def test_normalization_and_exact_match():
    assert normalize_text("  EXAMPLE-FEN 500 mg ") == "example fen 500 mg"
    assert exact_match("Examplefen", MEDICINES[0])


def test_rank_prefers_strength_that_matches_query():
    results = rank_candidates("Examplefen 500 mg", MEDICINES)
    assert [item["medicine"]["medicine_id"] for item in results] == [1, 2]
    assert results[0]["match_score"] > results[1]["match_score"]


def test_unrelated_query_has_no_reliable_candidate():
    assert rank_candidates("zzqvxx unknown", MEDICINES) == []
