---
# The examples that dev/update_docs runs for the `run` blocks below.
pytest_bazel_examples:
  collected:
    target: '//examples/ignore_imported_tests:collected_test'
    keep: 'PASSED|passed'
  ignore_imported_tests:
    target: '//examples/ignore_imported_tests:ignore_imported_tests_test'
    keep: 'PASSED|passed'
---

# Tests imported into a test module

An opt-in flag, set `PYTEST_BAZEL_IGNORE_IMPORTED_TESTS=1` to turn it on. It
will be on by default in the next major release.

pytest collects the test classes and functions that a test module imports, so
a test shared through the `deps` of many targets runs again in each of them.
With the flag, `pytest_bazel` sets `collect_imported_tests = false` on pytest
8.4+, unless the pytest config file sets it, so that only the tests defined in
a test module run.

<!-- source: examples/ignore_imported_tests/test_a.py -->
```{code-block} python
:caption: examples/ignore_imported_tests/test_a.py

from examples.ignore_imported_tests.shared import TestShared  # noqa: F401


def test_a():
    pass
```
<!-- end -->

By default:

<!-- run: collected -->
```console
$ bazel test //examples/ignore_imported_tests:collected_test
//examples/ignore_imported_tests:collected_test PASSED in <time>
$ cat bazel-testlogs/examples/ignore_imported_tests/collected_test/test.log
examples/ignore_imported_tests/test_a.py::TestShared::test_shared PASSED [ 50%]
examples/ignore_imported_tests/test_a.py::test_a PASSED                  [100%]
============================== 2 passed in <time> ===============================
```
<!-- end -->

With `PYTEST_BAZEL_IGNORE_IMPORTED_TESTS=1`:

<!-- run: ignore_imported_tests -->
```console
$ bazel test //examples/ignore_imported_tests:ignore_imported_tests_test
//examples/ignore_imported_tests:ignore_imported_tests_test PASSED in <time>
$ cat bazel-testlogs/examples/ignore_imported_tests/ignore_imported_tests_test/test.log
examples/ignore_imported_tests/test_a.py::test_a PASSED                  [100%]
============================== 1 passed in <time> ===============================
```
<!-- end -->
