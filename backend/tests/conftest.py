from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_rss_xml() -> str:
    return (FIXTURES_DIR / "sample_rss.xml").read_text()
