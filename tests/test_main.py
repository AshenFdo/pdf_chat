import asyncio
from types import SimpleNamespace

import app.main as app_main


def test_lifespan_creates_data_directory_before_database_setup(tmp_path, monkeypatch) -> None:
    data_dir = tmp_path / "nested" / "data"

    def create_all(_engine) -> None:
        assert data_dir.is_dir()

    monkeypatch.setattr(app_main, "settings", SimpleNamespace(data_dir=data_dir))
    monkeypatch.setattr(
        app_main,
        "Base",
        SimpleNamespace(metadata=SimpleNamespace(create_all=create_all)),
    )

    async def run_lifespan() -> None:
        async with app_main.lifespan(app_main.app):
            pass

    asyncio.run(run_lifespan())
