import xml.etree.ElementTree as ET

import pytest

from pytest_bazel._impl.main import BazelEnv, _pytest_args, _pytest_version

pytest_plugins = ["pytester"]

_TESTS = """
import pytest

def test_even(subtests):
    for i in range(4):
        with subtests.test(msg="even", i=i):
            assert i % 2 == 0

def test_skips(subtests):
    with subtests.test(i=0):
        pytest.skip("not today")
    with subtests.test(i=1):
        pytest.xfail("not today either")

def test_ok(subtests):
    with subtests.test():
        pass
"""


def _run(pytester, *args):
    pytester.makepyfile(test_mod=_TESTS)
    xml_file = pytester.path / "out" / "test.xml"
    env = BazelEnv(
        {
            "BAZEL_TEST": "1",
            "XML_OUTPUT_FILE": str(xml_file),
            "TEST_TARGET": "//foo:bar_test",
        }
    )
    pytester.inline_run(*_pytest_args(args=list(args), env=env))
    suite = ET.parse(xml_file).getroot().find("testsuite")
    assert suite is not None
    return suite


def _failures(suite, name):
    case = next(c for c in suite.iter("testcase") if c.get("name") == name)
    return [f.get("message") for f in case.findall("failure")]


_needs_pytest_9 = pytest.mark.skipif(
    _pytest_version() < (9, 0), reason="subtests need pytest 9.0"
)


@_needs_pytest_9
@pytest.mark.parametrize(
    "args", [[], ["-v"], ["-p", "xdist", "-n", "2"]], ids=["quiet", "verbose", "xdist"]
)
def test_counts_the_tests(pytester, args):
    suite = _run(pytester, *args)

    # In any order, as xdist runs them in parallel.
    assert sorted(c.get("name", "") for c in suite.findall("testcase")) == [
        "test_even",
        "test_ok",
        "test_skips",
    ]
    assert suite.get("tests") == "3"
    assert suite.get("failures") == "1"
    assert suite.get("skipped") == "0"
    assert suite.get("errors") == "0"


@_needs_pytest_9
def test_names_the_failed_subtests(pytester):
    suite = _run(pytester)

    assert _failures(suite, "test_even") == [
        "[even] (i=1): assert (1 % 2) == 0",
        "[even] (i=3): assert (3 % 2) == 0",
        "contains 2 failed subtests",
    ]
    assert _failures(suite, "test_ok") == []


def test_loaded_with_the_xml_output():
    args = _pytest_args(
        args=[], env=BazelEnv({"BAZEL_TEST": "1", "XML_OUTPUT_FILE": "/out/test.xml"})
    )

    loaded = "pytest_bazel._impl.junit_subtests" in args
    assert loaded == (_pytest_version() >= (9, 0))


def test_not_loaded_without_the_xml_output():
    args = _pytest_args(args=[], env=BazelEnv({"BAZEL_TEST": "1"}))

    assert "pytest_bazel._impl.junit_subtests" not in args


if __name__ == "__main__":
    from pytest_bazel import main

    main()
