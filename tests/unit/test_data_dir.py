from pathlib import Path

from tauso.data import data as data_mod


def test_get_data_dir_prefers_mapgap_env(monkeypatch, tmp_path):
    mg = tmp_path / "mapgap_dir"
    legacy = tmp_path / "tauso_dir"
    monkeypatch.setenv("MAPGAP_DATA_DIR", str(mg))
    monkeypatch.setenv("TAUSO_DATA_DIR", str(legacy))

    result = Path(data_mod.get_data_dir())
    assert result == mg
    assert mg.is_dir()
    assert not legacy.exists()


def test_get_data_dir_falls_back_to_legacy_tauso_env(monkeypatch, tmp_path):
    legacy = tmp_path / "tauso_dir"
    monkeypatch.delenv("MAPGAP_DATA_DIR", raising=False)
    monkeypatch.setenv("TAUSO_DATA_DIR", str(legacy))

    result = Path(data_mod.get_data_dir())
    assert result == legacy
    assert legacy.is_dir()


def test_get_data_dir_reuses_existing_legacy_user_dir(monkeypatch, tmp_path):
    monkeypatch.delenv("MAPGAP_DATA_DIR", raising=False)
    monkeypatch.delenv("TAUSO_DATA_DIR", raising=False)
    legacy = tmp_path / "tauso"
    legacy.mkdir()
    monkeypatch.setattr(data_mod, "user_data_dir", lambda name: str(tmp_path / name))

    assert Path(data_mod.get_data_dir()) == legacy


def test_get_data_dir_uses_mapgap_user_dir_when_fresh(monkeypatch, tmp_path):
    monkeypatch.delenv("MAPGAP_DATA_DIR", raising=False)
    monkeypatch.delenv("TAUSO_DATA_DIR", raising=False)
    monkeypatch.setattr(data_mod, "user_data_dir", lambda name: str(tmp_path / name))

    result = Path(data_mod.get_data_dir())
    assert result == tmp_path / "mapgap"
    assert result.is_dir()
