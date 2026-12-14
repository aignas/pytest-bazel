import pytest

from pytest_bazel._impl.annotations import summary
from pytest_bazel._impl.main import BazelEnv, _pytest_args, _pytest_version

pytest_plugins = ["pytester"]

_TESTS = """
import pytest

def test_ok(): pass
def test_bad(): assert False
@pytest.mark.skip
def test_skipped(): pass
@pytest.fixture
def broken(): raise RuntimeError
def test_error(broken): pass
"""


def _run(pytester, tmp_path):
    annotations = tmp_path / "annotations"
    annotations.mkdir()
    env = BazelEnv(
        {"BAZEL_TEST": "1", "TEST_UNDECLARED_OUTPUTS_ANNOTATIONS_DIR": str(annotations)}
    )
    pytester.inline_run(*_pytest_args(args=[], env=env))
    return annotations / "pytest_bazel.part"


def test_annotation(pytester, tmp_path):
    pytester.makepyfile(test_mod=_TESTS)

    part = _run(pytester, tmp_path)

    assert part.read_text().splitlines() == [
        "pytest: 1 failed, 1 error, 1 passed, 1 skipped",
        "FAILED test_mod.py::test_bad",
        "ERROR test_mod.py::test_error",
    ]


def test_annotation_without_tests(pytester, tmp_path):
    pytester.makepyfile(test_mod="")

    assert _run(pytester, tmp_path).read_text() == "pytest: no tests ran\n"


def test_not_loaded_without_the_dir():
    args = _pytest_args(args=[], env=BazelEnv({"BAZEL_TEST": "1"}))

    assert "pytest_bazel._impl.annotations" not in args


class _Report:
    def __init__(self, nodeid):
        self.nodeid = nodeid


def test_failures_are_capped():
    stats = {"failed": [_Report(f"t.py::test_{i}") for i in range(25)]}

    lines = summary(stats).splitlines()

    assert lines[0] == "pytest: 25 failed"
    assert len(lines) == 1 + 20 + 1
    assert lines[-1] == "... and 5 more, see the test log"


class _Context:
    def __init__(self, msg, **kwargs):
        self.msg = msg
        self.kwargs = kwargs


class _SubtestReport(_Report):
    def __init__(self, nodeid, msg=None, **kwargs):
        super().__init__(nodeid)
        self.context = _Context(msg, **kwargs)


def test_subtests_are_counted_on_their_own():
    stats = {
        "failed": [
            _SubtestReport("t.py::test_a", "check", i=1),
            _SubtestReport("t.py::test_a", "check", i=2),
            _Report("t.py::test_a"),
            _SubtestReport("t.py::test_b"),
            _Report("t.py::test_b"),
        ],
        "passed": [_Report("t.py::test_c")],
        "subtests passed": [_SubtestReport("t.py::test_a", "check", i=0)],
    }

    assert summary(stats).splitlines() == [
        "pytest: 2 failed, 1 passed, 3 subtests failed, 1 subtests passed",
        "SUBFAILED[check] (i=1) t.py::test_a",
        "SUBFAILED[check] (i=2) t.py::test_a",
        "FAILED t.py::test_a",
        "SUBFAILED(<subtest>) t.py::test_b",
        "FAILED t.py::test_b",
    ]


@pytest.mark.skipif(_pytest_version() < (9, 0), reason="subtests need pytest 9.0")
def test_annotation_with_subtests(pytester, tmp_path):
    pytester.makepyfile(
        test_mod="""
def test_sub(subtests):
    for i in range(3):
        with subtests.test(msg="check", i=i):
            assert i == 0

def test_ok():
    pass
"""
    )

    part = _run(pytester, tmp_path)

    # pytest counts passed subtests only with `-v`.
    assert part.read_text().splitlines() == [
        "pytest: 1 failed, 1 passed, 2 subtests failed",
        "SUBFAILED[check] (i=1) test_mod.py::test_sub",
        "SUBFAILED[check] (i=2) test_mod.py::test_sub",
        "FAILED test_mod.py::test_sub",
    ]


if __name__ == "__main__":
    from pytest_bazel import main

    main()
