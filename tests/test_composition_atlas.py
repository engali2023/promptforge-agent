from app.knowledge.composition_frames import get_frame, list_frames

def test_atlas_has_110_unique_cards():
    cards = list_frames()
    assert len(cards) == 110
    assert len({card["id"] for card in cards}) == 110

def test_frame_lookup_is_case_insensitive():
    assert get_frame("cf-001")["name"] == "Rule of Thirds"

def test_category_filter_is_case_insensitive():
    cards = list_frames("product")
    assert cards
    assert all("product" in card["category"].casefold() for card in cards)
