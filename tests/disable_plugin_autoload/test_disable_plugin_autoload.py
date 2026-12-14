import pytest

from pytest_bazel._impl.main import BazelEnv, _prepare

pytest_plugins = ["pytester"]

_FLAG = "PYTEST_BAZEL_DISABLE_PLUGIN_AUTOLOAD"
_VAR = "PYTEST_DISABLE_PLUGIN_AUTOLOAD"


def _prepared(**env):
    bazel_env = BazelEnv({"BAZEL_TEST": "1", **env})
    _prepare(bazel_env)
    return bazel_env.env


def test_sets_the_env_var():
    assert _prepared(**{_FLAG: "1"})[_VAR] == "1"


@pytest.mark.parametrize("env", [{}, {_FLAG: "0"}], ids=["default", "off"])
def test_off(env):
    assert _VAR not in _prepared(**env)


def test_keeps_the_value_of_the_user():
    assert _prepared(**{_FLAG: "1", _VAR: "true"})[_VAR] == "true"


def test_not_without_bazel_test():
    env = BazelEnv({_FLAG: "1"})
    _prepare(env)

    assert _VAR not in env.env


@pytest.mark.parametrize(
    ("autoload", "args", "loaded"),
    [
        ("0", [], True),
        ("1", [], False),
        ("1", ["-p", "xdist"], True),
    ],
    ids=["autoload", "disabled", "disabled_with_p"],
)
def test_plugins_of_deps(pytester, monkeypatch, autoload, args, loaded):
    """pytest-xdist is in the `deps`, but is only loaded with `-p`."""
    if autoload == "1":
        monkeypatch.setenv(_VAR, "1")
    else:
        monkeypatch.delenv(_VAR, raising=False)
    pytester.makepyfile("def test_ok(): pass")

    result = pytester.runpytest_subprocess(*args, "--co")

    assert result.ret == pytest.ExitCode.OK
    # The header lists the plugins of packages, e.g. `plugins: xdist-3.8.0`.
    assert ("xdist-" in result.stdout.str()) == loaded


if __name__ == "__main__":
    from pytest_bazel import main

    main()
