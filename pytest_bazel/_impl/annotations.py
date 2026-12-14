"""Write a summary of the test results as a bazel test annotation.

`pytest_bazel._impl.main` loads this plugin when bazel sets
`TEST_UNDECLARED_OUTPUTS_ANNOTATIONS_DIR`. Bazel adds the `*.part` files in
that directory to `bazel-testlogs/<target>/test.outputs_manifest/ANNOTATIONS`.
See https://bazel.build/reference/test-encyclopedia#test-interaction-filesystem
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from pytest_bazel._impl.subtests import subtest_name

if TYPE_CHECKING:
    # `pytest.TerminalReporter` is public since pytest 8.4 only.
    from _pytest.terminal import TerminalReporter

# The order in which outcomes are listed in the summary.
_OUTCOMES = ("failed", "error", "passed", "skipped", "xfailed", "xpassed", "deselected")

# Keep the annotation short, it is meant to be read at a glance.
_MAX_FAILURES = 20


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add the option for the annotations directory."""
    group = parser.getgroup("bazel", "Bazel integration")
    group.addoption(
        "--bazel-annotations-dir",
        metavar="DIR",
        help="Directory to write the summary annotation to, the value of "
        "TEST_UNDECLARED_OUTPUTS_ANNOTATIONS_DIR.",
    )


def summary(stats: Mapping[str, Sequence[object]]) -> str:
    """Return the annotation text for the terminal reporter `stats`.

    The failed subtests of a test are in `stats["failed"]` too, so count the
    tests by their node ids and the subtests on their own.
    """
    counts = []
    subtest_counts = []
    for outcome in _OUTCOMES:
        reports = stats.get(outcome, [])
        tests = {getattr(r, "nodeid", r) for r in reports if not subtest_name(r)}
        if tests:
            counts.append(f"{len(tests)} {outcome}")
        subtests = sum(1 for r in reports if subtest_name(r))
        if subtests:
            subtest_counts.append(f"{subtests} subtests {outcome}")
    passed_subtests = len(stats.get("subtests passed", []))
    if passed_subtests:
        subtest_counts.append(f"{passed_subtests} subtests passed")
    counts.extend(subtest_counts)
    lines = ["pytest: " + (", ".join(counts) or "no tests ran")]

    # Without duplicates, in order, with the subtests like pytest shows them.
    failures = []
    for outcome in ("failed", "error"):
        for report in stats.get(outcome, []):
            nodeid = getattr(report, "nodeid", report)
            subtest = subtest_name(report)
            prefix = (
                outcome.upper() if subtest is None else f"SUB{outcome.upper()}{subtest}"
            )
            failures.append(f"{prefix} {nodeid}")
    failures = list(dict.fromkeys(failures))

    lines.extend(failures[:_MAX_FAILURES])
    if len(failures) > _MAX_FAILURES:
        lines.append(f"... and {len(failures) - _MAX_FAILURES} more, see the test log")

    return "\n".join(lines) + "\n"


def pytest_terminal_summary(
    terminalreporter: "TerminalReporter", config: pytest.Config
) -> None:
    """Write the summary annotation."""
    directory = config.getoption("bazel_annotations_dir")
    if not directory:
        return

    text = summary(terminalreporter.stats)
    (Path(directory) / "pytest_bazel.part").write_text(text)
