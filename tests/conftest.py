from dataclasses import replace
from pathlib import Path

import pytest

from aeroguard.config import settings
from aeroguard.pipeline import DroneSecurityPipeline
from aeroguard.storage import Storage


@pytest.fixture
def pipeline(tmp_path: Path):
    config = replace(settings, database_path=tmp_path / "test.db")
    storage = Storage(config.database_path)
    return DroneSecurityPipeline(config=config, storage=storage)
