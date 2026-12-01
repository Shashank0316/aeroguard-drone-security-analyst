"""Deterministic parser for the assignment's simulated, text-described frames.

This is deliberately the reproducible baseline. Real image understanding is
provided separately by the optional VLM adapter in aeroguard.vision.vlm.
"""

from __future__ import annotations

import re
import unicodedata

from aeroguard.models import Detection

COLORS = ("blue", "red", "white", "black", "silver", "gray", "grey", "green", "yellow")
VEHICLE_PATTERNS = (
    (re.compile(r"\bford\s*f[- ]?150\b", re.I), "Ford", "F150", "truck"),
    (re.compile(r"\b(delivery\s+)?van\b", re.I), None, "van", "van"),
    (re.compile(r"\b(pick[ -]?up|truck)\b", re.I), None, "truck", "truck"),
    (re.compile(r"\b(sedan|car)\b", re.I), None, "sedan", "car"),
    (re.compile(r"\b(suv)\b", re.I), None, "SUV", "SUV"),
)
PERSON_RE = re.compile(r"\b(person|man|woman|individual|security guard|people)\b", re.I)
APPAREL_RE = re.compile(
    r"\b(wearing|in)\s+(?:a\s+)?(dark|black|blue|gray|grey|red|white)\s+"
    r"(jacket|hoodie|coat|shirt|vest)\b",
    re.I,
)


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def _activity(text: str) -> str:
    rules = (
        (r"\b(loiter|standing|stands|staying|remains|remain|without moving|stationary)\b", "stationary"),
        (r"\b(enter|enters|entered|entering|drives into|approaches)\b", "entering"),
        (r"\b(exit|exits|left|leaves|leaving|drives away)\b", "leaving"),
        (r"\b(parked|parks|parking)\b", "parked"),
        (r"\b(walk|walks|walking|runs|running)\b", "moving"),
    )
    for pattern, label in rules:
        if re.search(pattern, text, re.I):
            return label
    return "observed"


def extract_detections(description: str, zone: str, confidence: float = 0.72) -> list[Detection]:
    """Extract simple objects/attributes from a simulated frame description.

    Entity keys group similar appearances across frames. They must not be
    interpreted as biometric identity or definitive license-plate recognition.
    """
    text = " ".join(description.split())
    normalized_zone = _normalize(zone) or "unknown_zone"
    detections: list[Detection] = []
    used_vehicle_pattern = False

    for pattern, make, model, label in VEHICLE_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        color = next((candidate for candidate in COLORS if re.search(rf"\b{candidate}\b", text, re.I)), None)
        canonical_model = _normalize(model)
        key_parts = ["vehicle"]
        if color:
            key_parts.append(color)
        if make:
            key_parts.append(_normalize(make))
        key_parts.append(canonical_model)
        attributes = {"make": make, "model": model, "color": color, "zone": zone, "vehicle_class": label}
        attributes = {k: v for k, v in attributes.items() if v is not None}
        detections.append(
            Detection(
                entity_type="vehicle",
                label=" ".join(part for part in [color, make, model] if part) or label,
                entity_key="_".join(key_parts),
                attributes=attributes,
                activity=_activity(text),
                confidence=confidence,
            )
        )
        used_vehicle_pattern = True
        # Avoid duplicate generic-truck detections after a specific model match.
        if make or model.lower() != "truck":
            break

    if PERSON_RE.search(text):
        attire_match = APPAREL_RE.search(text)
        attire = f"{attire_match.group(2).lower()}_{attire_match.group(3).lower()}" if attire_match else "unspecified"
        detections.append(
            Detection(
                entity_type="person",
                label=f"person ({attire.replace('_', ' ')})" if attire != "unspecified" else "person",
                entity_key=f"person_appearance_{attire}_{normalized_zone}",
                attributes={"attire": attire, "zone": zone, "identity_basis": "appearance_group"},
                activity=_activity(text),
                confidence=confidence,
            )
        )

    if re.search(r"\b(drone|uav)\b", text, re.I):
        detections.append(
            Detection(
                entity_type="drone",
                label="drone",
                entity_key="drone_unidentified",
                attributes={"zone": zone},
                activity=_activity(text),
                confidence=confidence,
            )
        )

    if re.search(r"\b(dog|cat|bird|animal)\b", text, re.I):
        animal = re.search(r"\b(dog|cat|bird|animal)\b", text, re.I).group(1).lower()
        detections.append(
            Detection(
                entity_type="animal",
                label=animal,
                entity_key=f"animal_{animal}_{normalized_zone}",
                attributes={"zone": zone},
                activity=_activity(text),
                confidence=confidence,
            )
        )

    if not detections:
        detections.append(
            Detection(
                entity_type="other",
                label="unclassified activity",
                entity_key=f"other_{normalized_zone}",
                attributes={"zone": zone},
                activity=_activity(text),
                confidence=min(confidence, 0.5),
            )
        )
    return detections
