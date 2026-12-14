"""Tell the subtests apart in the JUnit XML report of pytest >= 9.0.

`pytest_bazel._impl.main` loads this plugin with `--junitxml`. pytest adds a
`<failure>` to the `<testcase>` of a test for each of its failed subtests,
without saying which subtest failed, and counts each subtest as a test of the
`<testsuite>`, e.g. `tests="5"` for two `<testcase>`s.

Name the subtest in the `message` of its `<failure>`, like the short test
summary of pytest does, and count only the `<testcase>`s.
"""

from typing import TYPE_CHECKING

import pytest

# Not public, but pytest_bazel uses it only to change what pytest writes.
from _pytest.junitxml import xml_key

from pytest_bazel._impl.subtests import subtest_name

if TYPE_CHECKING:
    from _pytest.junitxml import LogXML


class _Subtests:
    """Fix the report of the subtests in the `LogXML` of pytest."""

    def __init__(self, xml: "LogXML") -> None:
        self.xml = xml
        # How many times LogXML counted a subtest, by the key of its stats.
        self.counts: dict[str, int] = {}

    @pytest.hookimpl(trylast=True)
    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        """Name the subtest in its `<failure>`, after LogXML added it."""
        name = subtest_name(report)
        if name is None or report.when != "call":
            return
        if report.passed:
            key = "passed"
        elif report.failed and not hasattr(report, "wasxfail"):
            key = "failure"
        else:
            key = "skipped"
        self.counts[key] = self.counts.get(key, 0) + 1
        if key != "failure":
            return

        nodes = self.xml.node_reporter(report).nodes
        failure = next((n for n in reversed(nodes) if n.tag == "failure"), None)
        if failure is not None:
            failure.set("message", f"{name}: {failure.get('message', '')}")

    @pytest.hookimpl(tryfirst=True)
    def pytest_sessionfinish(self) -> None:
        """Count only the tests, before LogXML writes the counts."""
        for key, count in self.counts.items():
            self.xml.stats[key] -= count


@pytest.hookimpl(trylast=True)
def pytest_configure(config: pytest.Config) -> None:
    """Register `_Subtests` for the LogXML of `--junitxml`, if any."""
    xml = config.stash.get(xml_key, None)
    if xml is not None:
        config.pluginmanager.register(_Subtests(xml), "pytest_bazel_junit_subtests")
