from aeroguard.parsing import extract_detections


def test_blue_ford_f150_extracts_attributes_and_stable_appearance_key():
    first = extract_detections("A blue Ford F150 enters the gate.", "Main Gate")
    second = extract_detections("A blue Ford F-150 is parked beside the garage.", "Main Gate")
    assert first[0].entity_type == "vehicle"
    assert first[0].attributes["make"] == "Ford"
    assert first[0].attributes["model"] == "F150"
    assert first[0].entity_key == second[0].entity_key


def test_person_attire_is_only_an_appearance_group():
    detections = extract_detections("A person wearing a dark jacket stands by the gate.", "Main Gate")
    person = detections[0]
    assert person.entity_type == "person"
    assert person.attributes["identity_basis"] == "appearance_group"
    assert "dark_jacket" in person.entity_key
