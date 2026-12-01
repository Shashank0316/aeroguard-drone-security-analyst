from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "dashboard.py").read_text(encoding="utf-8")


def test_dashboard_uses_native_streamlit_download_button():
    assert "st.download_button(" in SOURCE


def test_download_button_uses_pdf_filename_and_mime_type():
    assert 'file_name="AEROGUARD_Technical_Report.pdf"' in SOURCE
    assert 'mime="application/pdf"' in SOURCE
    assert 'data=report_path.read_bytes()' in SOURCE


def test_dashboard_removes_broken_shareable_pdf_controls():
    assert "Open shareable PDF report" not in SOURCE
    assert "Exact Documentation Link for the portal" not in SOURCE
    assert "public_static_url" not in SOURCE


def test_technical_report_is_a_valid_local_pdf_download_asset():
    report = ROOT / "reports" / "AEROGUARD_Technical_Report.pdf"
    assert report.is_file()
    assert report.read_bytes().startswith(b"%PDF-")
