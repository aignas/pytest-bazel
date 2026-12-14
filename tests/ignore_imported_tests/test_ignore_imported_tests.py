import pytest

from pytest_bazel._impl.main import BazelEnv, _pytest_args, _pytest_version

pytest_plugins = ["pytester"]

_FLAG = "PYTEST_BAZEL_IGNORE_IMPORTED_TESTS"
_ARG = "collect_imported_tests=false"

_needs_pytest_8_4 = pytest.mark.skipif(
    _pytest_version() < (8, 4), reason="collect_imported_tests needs pytest 8.4"
)


def _args(**env):
    return _pytest_args(args=[], env=BazelEnv({"BAZEL_TEST": "1", **env}))


@_needs_pytest_8_4
def test_args():
    args = _args(**{_FLAG: "1"})

    assert args[args.index(_ARG) - 1] == "-o"


@pytest.mark.parametrize("env", [{}, {_FLAG: "0"}], ids=["default", "off"])
def test_off(env):
    assert _ARG not in _args(**env)


def test_needs_pytest_8_4(monkeypatch):
    monkeypatch.setattr(pytest, "version_tuple", (8, 3, 0))

    assert _ARG not in _args(**{_FLAG: "1"})


def test_config_file_wins(pytester):
    pytester.makeini("[pytest]\ncollect_imported_tests = true\n")

    assert _ARG not in _args(**{_FLAG: "1"})


@_needs_pytest_8_4
@pytest.mark.parametrize(("flag", "passed"), [("0", 3), ("1", 2)])
def test_imported_tests(pytester, flag, passed):
    pytester.makepyfile(
        shared="class TestShared:\n    def test_shared(self): pass\n",
        test_a="from shared import TestShared\n\ndef test_a(): pass\n",
        test_b="def test_b(): pass\n",
    )
    pytester.syspathinsert()

    rec = pytester.inline_run(*_args(**{_FLAG: flag}))

    rec.assertoutcome(passed=passed)


if __name__ == "__main__":
    from pytest_bazel import main

    main()
