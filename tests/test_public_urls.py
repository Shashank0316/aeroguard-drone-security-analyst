import pytest

from aeroguard.public_urls import DEFAULT_PUBLIC_APP_URL, public_static_url


def test_public_static_url_is_absolute_and_uses_root_static_route():
    url = public_static_url("AEROGUARD_Technical_Report.pdf")
    assert url == (
        f"{DEFAULT_PUBLIC_APP_URL}/app/static/AEROGUARD_Technical_Report.pdf"
    )
    assert "/~/+/" not in url


def test_public_static_url_supports_custom_app_origin():
    url = public_static_url("reports/report final.pdf", "https://example.streamlit.app/")
    assert url == "https://example.streamlit.app/app/static/reports/report%20final.pdf"


@pytest.mark.parametrize(
    "filename",
    ["", "../secret.pdf", "/secret.pdf", "static/../secret.pdf"],
)
def test_public_static_url_rejects_unsafe_file_paths(filename):
    with pytest.raises(ValueError):
        public_static_url(filename)


def test_public_static_url_rejects_invalid_base_url():
    with pytest.raises(ValueError):
        public_static_url("report.pdf", "javascript:alert(1)")
