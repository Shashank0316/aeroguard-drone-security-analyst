"""Optional OpenAI-compatible VLM adapter (e.g. Ollama + Qwen2.5-VL).

The default assignment path uses simulated descriptions. This module enables
actual image-frame analysis when a local or remote VLM endpoint is configured.
"""

from __future__ import annotations

import base64
import json
import mimetypes
import re
from pathlib import Path
from typing import Any

from aeroguard.config import settings
from aeroguard.models import AnalysisResult, Detection, FrameInput
from aeroguard.parsing import extract_detections


class VLMConfigurationError(RuntimeError):
    pass


def _data_url(image_path: str) -> str:
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Frame image does not exist: {path}")
    mime_type = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def _extract_json(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.I)
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.S)
        if not match:
            raise ValueError("VLM response did not contain a JSON object")
        value = json.loads(match.group(0))
    if not isinstance(value, dict):
        raise ValueError("VLM response must be a JSON object")
    return value


class VLMAnalyzer:
    """Analyze actual image frames via an OpenAI-compatible chat-completions API."""

    def __init__(self, model: str | None = None, base_url: str | None = None, api_key: str | None = None):
        self.model = model or settings.vlm_model
        self.base_url = base_url or settings.openai_base_url
        self.api_key = api_key or settings.openai_api_key

    def analyze(self, frame: FrameInput) -> AnalysisResult:
        if not frame.image_path:
            raise ValueError("image_path is required for VLM image analysis")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise VLMConfigurationError(
                "Install the optional VLM dependency with `pip install -e .[vlm]`."
            ) from exc

        client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        prompt = (
            "You are analyzing one surveillance frame from a property-monitoring drone. "
            "Return ONLY valid JSON with keys frame_description and detections. "
            "detections must be an array of objects with entity_type (person, vehicle, animal, drone, other), "
            "label, attributes (object), activity, and confidence (0 to 1). "
            "Do not infer a person's identity, intent, or criminality. Describe observable facts only. "
            f"Telemetry: time={frame.telemetry.captured_at.isoformat()}, "
            f"zone={frame.telemetry.location}, altitude_m={frame.telemetry.altitude_m}."
        )
        response = client.chat.completions.create(
            model=self.model,
            temperature=0.1,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": _data_url(frame.image_path)}},
                    ],
                }
            ],
        )
        raw = response.choices[0].message.content or ""
        parsed = _extract_json(raw)
        normalized: list[Detection] = []
        for index, item in enumerate(parsed.get("detections", [])):
            if not isinstance(item, dict):
                continue
            entity_type = item.get("entity_type", "other")
            if entity_type not in {"person", "vehicle", "animal", "drone", "other"}:
                entity_type = "other"
            label = str(item.get("label") or entity_type)
            attributes = item.get("attributes") if isinstance(item.get("attributes"), dict) else {}
            # VLM-suggested keys are normalized as appearance groups; no identity claims.
            key = str(item.get("entity_key") or f"{entity_type}_vlm_{re.sub(r'[^a-z0-9]+', '_', label.lower()).strip('_')}")
            try:
                confidence = float(item.get("confidence", 0.65))
            except (TypeError, ValueError):
                confidence = 0.5
            normalized.append(
                Detection(
                    entity_type=entity_type,
                    label=label,
                    entity_key=key,
                    attributes={**attributes, "identity_basis": "vlm_appearance_group"},
                    activity=str(item.get("activity") or "observed"),
                    confidence=max(0.0, min(1.0, confidence)),
                )
            )
        description = str(parsed.get("frame_description") or frame.description)
        if not normalized:
            normalized = extract_detections(description, frame.telemetry.location, confidence=0.5)
        return AnalysisResult(
            frame_id=frame.frame_id,
            description=description,
            detections=normalized,
            provider=f"openai-compatible:{self.model}",
            raw_model_output=raw,
        )
