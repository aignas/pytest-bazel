import pytest

from pytest_bazel._impl.main import BazelEnv, _pytest_version
from pytest_bazel._impl.main import main as _main

pytest_plugins = ["pytester"]


def _env(failure_file):
    return BazelEnv(
        {"BAZEL_TEST": "1", "TEST_INFRASTRUCTURE_FAILURE_FILE": str(failure_file)}
    )


@pytest.mark.parametrize(
    "exit_code",
    [pytest.ExitCode.INTERNAL_ERROR, pytest.ExitCode.USAGE_ERROR],
    ids=lambda c: c.name,
)
def test_written_when_pytest_fails(tmp_path, exit_code):
    failure_file = tmp_path / "infrastructure_failure"

    got = _main(args=["-q"], pytest_main=lambda _: exit_code, env=_env(failure_file))

    assert got == exit_code
    assert exit_code.name in failure_file.read_text()


@pytest.mark.parametrize(
    "exit_code",
    [
        pytest.ExitCode.OK,
        pytest.ExitCode.TESTS_FAILED,
        pytest.ExitCode.INTERRUPTED,
        pytest.ExitCode.NO_TESTS_COLLECTED,
    ],
    ids=lambda c: c.name,
)
def test_not_written_when_tests_run(tmp_path, exit_code):
    failure_file = tmp_path / "infrastructure_failure"

    _main(args=["-q"], pytest_main=lambda _: exit_code, env=_env(failure_file))

    assert not failure_file.exists()


def test_unknown_flag(pytester, tmp_path):
    pytester.makepyfile("def test_ok(): pass")
    failure_file = tmp_path / "infrastructure_failure"

    got = _main(
        args=["--no-such-flag"],
        pytest_main=lambda args: pytester.runpytest(*args).ret,
        env=_env(failure_file),
    )

    assert got == pytest.ExitCode.USAGE_ERROR
    assert "unknown flag" in failure_file.read_text()


def test_written_when_pytest_raises(tmp_path):
    failure_file = tmp_path / "infrastructure_failure"
    premature_exit_file = tmp_path / "premature_exit"
    env = BazelEnv(
        {
            **_env(failure_file).env,
            "TEST_PREMATURE_EXIT_FILE": str(premature_exit_file),
        }
    )

    def pytest_main(_):
        raise ImportError("Error importing plugin \"x\": No module named 'x'")

    got = _main(args=["-q"], pytest_main=pytest_main, env=env)

    assert got == pytest.ExitCode.INTERNAL_ERROR
    assert "INTERNAL_ERROR" in failure_file.read_text()
    assert not premature_exit_file.exists()


@pytest.mark.parametrize(
    ("plugin", "env_var"),
    [("no_such_plugin", False), ("no_such_plugin", True), ("broken_plugin", False)],
    ids=["missing", "missing_in_PYTEST_PLUGINS", "broken"],
)
def test_plugin_that_fails_to_import(pytester, monkeypatch, tmp_path, plugin, env_var):
    # pytest < 9.2 raises, pytest >= 9.2 returns USAGE_ERROR for a missing
    # plugin and INTERNAL_ERROR for a broken one.
    pytester.makepyfile(
        test_mod="def test_ok(): pass",
        broken_plugin="raise RuntimeError('broken')",
    )
    pytester.syspathinsert()
    if env_var:
        monkeypatch.setenv("PYTEST_PLUGINS", plugin)
    args = [] if env_var else ["-p", plugin]
    failure_file = tmp_path / "infrastructure_failure"

    got = _main(
        args=args,
        pytest_main=lambda args: pytester.inline_run(*args).ret,
        env=_env(failure_file),
    )

    assert got in (pytest.ExitCode.INTERNAL_ERROR, pytest.ExitCode.USAGE_ERROR)
    assert pytest.ExitCode(got).name in failure_file.read_text()


@pytest.mark.skipif(
    _pytest_version() < (9, 2), reason="a missing -c is a usage error since 9.2"
)
def test_missing_config_file(pytester, tmp_path):
    pytester.makepyfile("def test_ok(): pass")
    failure_file = tmp_path / "infrastructure_failure"

    got = _main(
        args=["-c", "no_such_pytest.ini"],
        pytest_main=lambda args: pytester.runpytest(*args).ret,
        env=_env(failure_file),
    )

    assert got == pytest.ExitCode.USAGE_ERROR
    assert "USAGE_ERROR" in failure_file.read_text()


if __name__ == "__main__":
    from pytest_bazel import main

    main()
