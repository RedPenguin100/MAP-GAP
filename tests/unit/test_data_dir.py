from pathlib import Path

from mapgap.data import data as data_mod


def test_get_data_dir_uses_mapgap_env(monkeypatch, tmp_path):
    mg = tmp_path / "mapgap_dir"
    monkeypatch.setenv("MAPGAP_DATA_DIR", str(mg))

    result = Path(data_mod.get_data_dir())
    assert result == mg
    assert mg.is_dir()


def test_get_data_dir_uses_default_user_dir(monkeypatch, tmp_path):
    monkeypatch.delenv("MAPGAP_DATA_DIR", raising=False)
    monkeypatch.setattr(data_mod, "user_data_dir", lambda name: str(tmp_path / name))

    result = Path(data_mod.get_data_dir())
    assert result == tmp_path / "mapgap"
    assert result.is_dir()
