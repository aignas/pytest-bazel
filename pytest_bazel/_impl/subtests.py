"""Tell the reports of subtests apart from the reports of tests."""

from typing import Optional


def subtest_name(report: object) -> Optional[str]:
    """Return how pytest names the subtest of `report`, or None for a test.

    pytest >= 9.0 reports subtests with the node id of their test, and names
    them like its short test summary, e.g. `[check] (i=1)` for
    `subtests.test(msg="check", i=1)`.
    """
    context = getattr(report, "context", None)
    if context is None:
        return None
    parts = []
    msg = getattr(context, "msg", None)
    if msg is not None:
        parts.append(f"[{msg}]")
    kwargs = getattr(context, "kwargs", None)
    if kwargs:
        parts.append("(" + ", ".join(f"{k}={v}" for k, v in kwargs.items()) + ")")
    return " ".join(parts) or "(<subtest>)"
