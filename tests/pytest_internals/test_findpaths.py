"""Guard the private API of pytest that `pytest_bazel._impl.config` uses.

`load_config_dict_from_file` is not public, so pytest may change it in any
release. These tests fail on the pytest versions that CI runs if it does, see
tests/pytest7/BUILD.bazel for the oldest one.
"""

import inspect

import pytest
from _pytest.config.findpaths import load_config_dict_from_file

from pytest_bazel._impl.config import _ini_values_or_none, _pytest_version

_TOOL_PYTEST = _pytest_version() >= (9, 0)


def _load(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text)
    return load_config_dict_from_file(path)


def _values(config):
    # The values are `ConfigValue`s since pytest 9.0.
    return {name: getattr(value, "value", value) for name, value in config.items()}


def test_signature():
    assert list(inspect.signature(load_config_dict_from_file).parameters) == [
        "filepath"
    ]


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("pytest.ini", "[pytest]\naddopts = -v\n"),
        ("tox.ini", "[pytest]\naddopts = -v\n"),
        ("setup.cfg", "[tool:pytest]\naddopts = -v\n"),
        ("pyproject.toml", "[tool.pytest.ini_options]\naddopts = '-v'\n"),
    ],
)
def test_values(tmp_path, name, text):
    assert _values(_load(tmp_path, name, text)) == {"addopts": "-v"}


@pytest.mark.skipif(not _TOOL_PYTEST, reason="[tool.pytest] needs pytest 9.0")
@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("pytest.toml", "[pytest]\naddopts = ['-v']\n"),
        ("pyproject.toml", "[tool.pytest]\naddopts = ['-v']\n"),
    ],
)
def test_toml_values(tmp_path, name, text):
    assert _values(_load(tmp_path, name, text)) == {"addopts": ["-v"]}


def test_pytest_ini_counts_without_section(tmp_path):
    assert _load(tmp_path, "pytest.ini", "[other]\nx = 1\n") == {}


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("tox.ini", "[other]\nx = 1\n"),
        ("setup.cfg", "[other]\nx = 1\n"),
        ("pyproject.toml", "[project]\nname = 'x'\n"),
    ],
)
def test_ignored_without_section(tmp_path, name, text):
    assert _load(tmp_path, name, text) is None


@pytest.mark.parametrize(
    ("name", "text", "error"),
    [
        ("pyproject.toml", "[tool.pytest\n", pytest.UsageError),
        ("setup.cfg", "[pytest]\naddopts = -v\n", pytest.fail.Exception),
    ],
    ids=["invalid_toml", "old_setup_cfg_section"],
)
def test_raises_for_invalid_files(tmp_path, name, text, error):
    with pytest.raises(error):
        _load(tmp_path, name, text)

    # pytest_bazel counts the file, so that pytest reports the error itself.
    assert _ini_values_or_none(tmp_path / name) == {}


@pytest.mark.skipif(not _TOOL_PYTEST, reason="[tool.pytest] needs pytest 9.0")
def test_raises_for_both_toml_tables(tmp_path):
    text = (
        "[tool.pytest]\naddopts = ['-v']\n[tool.pytest.ini_options]\naddopts = '-v'\n"
    )

    with pytest.raises(pytest.UsageError):
        _load(tmp_path, "pyproject.toml", text)

    assert _ini_values_or_none(tmp_path / "pyproject.toml") == {}


if __name__ == "__main__":
    from pytest_bazel import main

    main()
