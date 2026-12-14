---
# The examples that dev/update_docs runs for the `run` blocks below.
pytest_bazel_examples:
  annotations:
    target: '//examples/annotations:annotations_test'
    files: ['test.outputs_manifest/ANNOTATIONS']
  subtests:
    target: '//examples/subtests:subtests_test'
    files: ['test.outputs_manifest/ANNOTATIONS']
---

# A summary of the results in the test annotations

`pytest_bazel` writes the counts of the outcomes and the failed tests to the
annotations of the test, which bazel adds to
`bazel-testlogs/<target>/test.outputs_manifest/ANNOTATIONS`, so that tools
that read the test outputs can show them.

<!-- source: examples/annotations/test_annotations.py -->
```{code-block} python
:caption: examples/annotations/test_annotations.py

import pytest


def test_passes():
    pass


def test_fails():
    assert 1 + 1 == 3


@pytest.mark.skip(reason="not today")
def test_skipped():
    pass


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
```
<!-- end -->

<!-- run: annotations -->
```console
$ bazel test //examples/annotations:annotations_test
//examples/annotations:annotations_test FAILED in <time>
$ cat bazel-testlogs/examples/annotations/annotations_test/test.outputs_manifest/ANNOTATIONS
pytest: 1 failed, 1 passed, 1 skipped
FAILED examples/annotations/test_annotations.py::test_fails
```
<!-- end -->

## Subtests

pytest 9.0 reports each failed subtest as a failure of its test too, so
`pytest_bazel` counts the tests and the subtests on their own, and lists the
failed subtests like pytest does in its short test summary. pytest counts the
subtests that pass only with `-v`.

<!-- source: examples/subtests/test_subtests.py -->
```{code-block} python
:caption: examples/subtests/test_subtests.py

def test_even(subtests):
    for i in range(4):
        with subtests.test(msg="even", i=i):
            assert i % 2 == 0


def test_ok():
    pass


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
```
<!-- end -->

<!-- run: subtests -->
```console
$ bazel test //examples/subtests:subtests_test
//examples/subtests:subtests_test FAILED in <time>
$ cat bazel-testlogs/examples/subtests/subtests_test/test.outputs_manifest/ANNOTATIONS
pytest: 1 failed, 1 passed, 2 subtests failed
SUBFAILED[even] (i=1) examples/subtests/test_subtests.py::test_even
SUBFAILED[even] (i=3) examples/subtests/test_subtests.py::test_even
FAILED examples/subtests/test_subtests.py::test_even
```
<!-- end -->
