import sys
from pathlib import Path

def test_project_structure():
    base_dir = Path(__file__).resolve().parent.parent
    assert (base_dir / "app.py").exists()
    assert (base_dir / "requirements.txt").exists()
    assert (base_dir / "src" / "analytics.py").exists()
    assert (base_dir / "src" / "data_loader.py").exists()

def test_requirements_file():
    base_dir = Path(__file__).resolve().parent.parent
    req_file = base_dir / "requirements.txt"
    content = req_file.read_text()
    assert "streamlit" in content
    assert "pandas" in content
    assert "plotly" in content

def test_python_path():
    assert sys.version_info[0] == 3
