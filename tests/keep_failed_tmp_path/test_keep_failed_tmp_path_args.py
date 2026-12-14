import pytest

from pytest_bazel._impl.main import BazelEnv, _pytest_args, _pytest_version
from pytest_bazel._impl.tmpdir import _clean_kept_basetemp

pytest_plugins = ["pytester"]

_FLAG = "PYTEST_BAZEL_KEEP_FAILED_TMP_PATH"
_TESTS = """
def test_ok(tmp_path):
    (tmp_path / "ok.txt").write_text("ok")

def test_bad(tmp_path):
    (tmp_path / "bad.txt").write_text("bad")
    assert False
"""


def _env(tmp_path, *, flag="1"):
    env = {
        "BAZEL_TEST": "1",
        "TEST_TMPDIR": str(tmp_path / "tmp"),
        "TEST_UNDECLARED_OUTPUTS_DIR": str(tmp_path / "outputs"),
    }
    if flag is not None:
        env[_FLAG] = flag
    return BazelEnv(env)


# Without `tmp_path_retention_policy`, pytest_bazel keeps no `tmp_path`.
_needs_pytest_7_3 = pytest.mark.skipif(
    _pytest_version() < (7, 3), reason="tmp_path_retention_policy needs pytest 7.3"
)


def _basetemp(args):
    return next(a for a in args if a.startswith("--basetemp="))


@_needs_pytest_7_3
def test_args(tmp_path):
    args = _pytest_args(args=[], env=_env(tmp_path))

    assert _basetemp(args) == f"--basetemp={tmp_path / 'outputs' / 'pytest'}"
    i = args.index("tmp_path_retention_policy=failed")
    assert args[i - 1] == "-o"


@_needs_pytest_7_3
def test_on_by_default(tmp_path):
    args = _pytest_args(args=[], env=_env(tmp_path, flag=None))

    assert _basetemp(args) == f"--basetemp={tmp_path / 'outputs' / 'pytest'}"
    assert "tmp_path_retention_policy=failed" in args


def test_can_be_turned_off(tmp_path):
    args = _pytest_args(args=[], env=_env(tmp_path, flag="0"))

    assert _basetemp(args) == f"--basetemp={tmp_path / 'tmp' / 'pytest'}"
    assert "tmp_path_retention_policy=failed" not in args


def test_no_basetemp_above_the_current_directory(tmp_path, monkeypatch):
    """E.g. a test that runs pytest_bazel from its own `tmp_path`."""
    cwd = tmp_path / "outputs" / "pytest" / "test_x0"
    cwd.mkdir(parents=True)
    monkeypatch.chdir(cwd)

    args = _pytest_args(args=[], env=_env(tmp_path))

    assert _basetemp(args) == f"--basetemp={tmp_path / 'tmp' / 'pytest'}"


def test_needs_pytest_7_3(tmp_path, monkeypatch):
    monkeypatch.setattr(pytest, "version_tuple", (7, 2, 0))

    args = _pytest_args(args=[], env=_env(tmp_path))

    assert _basetemp(args) == f"--basetemp={tmp_path / 'tmp' / 'pytest'}"


@_needs_pytest_7_3
def test_only_failed_tmp_paths_are_kept(pytester, tmp_path):
    pytester.makepyfile(test_mod=_TESTS)
    outputs = tmp_path / "outputs"
    outputs.mkdir()

    rec = pytester.inline_run(*_pytest_args(args=[], env=_env(tmp_path)))

    rec.assertoutcome(passed=1, failed=1)
    kept = sorted(p.name for p in outputs.rglob("*.txt"))
    assert kept == ["bad.txt"]


@_needs_pytest_7_3
def test_config_file_wins_for_the_retention_policy(pytester, tmp_path):
    pytester.makeini("[pytest]\ntmp_path_retention_policy = all\n")

    args = _pytest_args(args=[], env=_env(tmp_path))

    assert "tmp_path_retention_policy=failed" not in args
    assert f"--basetemp={tmp_path / 'outputs' / 'pytest'}" in args


def _tree(tmp_path):
    basetemp = tmp_path / "pytest"
    (basetemp / "test_a0").mkdir(parents=True)
    (basetemp / "test_a0" / "out.txt").write_text("kept")
    (basetemp / "test_acurrent").symlink_to(basetemp / "test_a0")
    (basetemp / "test_bcurrent").symlink_to(tmp_path / "gone")
    return basetemp


def test_clean_removes_the_links_of_failed_runs(tmp_path):
    basetemp = _tree(tmp_path)

    _clean_kept_basetemp(basetemp, passed=False)

    assert sorted(p.name for p in basetemp.iterdir()) == ["test_a0"]
    assert (basetemp / "test_a0" / "out.txt").read_text() == "kept"


def test_clean_removes_the_basetemp_of_passed_runs(tmp_path):
    basetemp = _tree(tmp_path)

    _clean_kept_basetemp(basetemp, passed=True)

    assert not basetemp.exists()


if __name__ == "__main__":
    from pytest_bazel import main

    main()
