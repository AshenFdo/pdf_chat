from pathlib import Path

from app.core.config import Settings


def test_chroma_dir_is_derived_from_data_dir(tmp_path: Path) -> None:
    settings = Settings(_env_file=None, data_dir=tmp_path)

    assert settings.chroma_dir == tmp_path / "chroma"
