import pytest

from pytest_bazel._impl.main import BazelEnv, _pytest_args, _pytest_version

pytest_plugins = ["pytester"]

_FLAG = "PYTEST_BAZEL_FULL_ASSERTION_DIFFS"
_ARGS = ["truncation_limit_lines=0", "truncation_limit_chars=0"]
_TESTS = """
def test_lines():
    got = "\\n".join(f"line {i}" for i in range(20))
    assert got == got.replace("line 1", "LINE 1")
"""

_needs_pytest_8_4 = pytest.mark.skipif(
    _pytest_version() < (8, 4), reason="truncation_limit_lines needs pytest 8.4"
)


def _args(args=(), **env):
    return _pytest_args(args=list(args), env=BazelEnv({"BAZEL_TEST": "1", **env}))


@_needs_pytest_8_4
def test_args():
    args = _args(**{_FLAG: "1"})

    for arg in _ARGS:
        assert args[args.index(arg) - 1] == "-o"


@pytest.mark.parametrize(
    "env",
    [
        pytest.param({}, id="off_by_default"),
        pytest.param({_FLAG: "0"}, id="off"),
        pytest.param({_FLAG: "1", "BUILD_WORKSPACE_DIRECTORY": "/ws"}, id="bazel_run"),
    ],
)
def test_no_args(env):
    args = _args(**env)

    assert not set(_ARGS) & set(args)


def test_needs_pytest_8_4(monkeypatch):
    monkeypatch.setattr(pytest, "version_tuple", (8, 3, 0))

    assert not set(_ARGS) & set(_args(**{_FLAG: "1"}))


def test_config_file_wins(pytester):
    pytester.makeini("[pytest]\ntruncation_limit_lines = 3\n")

    args = _args(**{_FLAG: "1"})

    assert "truncation_limit_lines=0" not in args


@_needs_pytest_8_4
@pytest.mark.parametrize(("flag", "truncated"), [("0", True), ("1", False)])
def test_explanation(pytester, flag, truncated):
    pytester.makepyfile(test_mod=_TESTS)

    result = pytester.runpytest(*_args(**{_FLAG: flag}))

    result.assert_outcomes(failed=1)
    assert ("Full output truncated" in result.stdout.str()) == truncated


if __name__ == "__main__":
    from pytest_bazel import main

    main()
