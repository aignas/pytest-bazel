---
# The examples that dev/update_docs runs for the `run` blocks below.
pytest_bazel_examples:
  truncated:
    target: '//examples/full_assertion_diffs:truncated_test'
    keep: '^E '
  full_assertion_diffs:
    target: '//examples/full_assertion_diffs:full_assertion_diffs_test'
    keep: '^E '
---

# Full explanations of failed asserts

An opt-in flag, set `PYTEST_BAZEL_FULL_ASSERTION_DIFFS=1` to turn it on. It
will be on by default in the next major release.

pytest cuts the explanation of a failed `assert` to 8 lines or 640 characters,
unless it runs with `-vv` or on CI, which it detects with the `CI` and
`BUILD_NUMBER` env vars that bazel does not pass to tests. Under `bazel test`
the test log is all there is, so with the flag `pytest_bazel` sets
`truncation_limit_lines` and `truncation_limit_chars` to `0` on pytest 8.4+,
unless the pytest config file sets them. Under `bazel run`, which has a
terminal, the explanation stays short.

<!-- source: examples/full_assertion_diffs/test_lines.py -->
```{code-block} python
:caption: examples/full_assertion_diffs/test_lines.py

def test_lines():
    got = "\n".join(f"line {i}" for i in range(12))
    assert got == got.replace("line 1", "LINE 1")
```
<!-- end -->

By default:

<!-- run: truncated -->
```console
$ bazel test //examples/full_assertion_diffs:truncated_test
//examples/full_assertion_diffs:truncated_test FAILED in <time>
$ cat bazel-testlogs/examples/full_assertion_diffs/truncated_test/test.log
E       AssertionError: assert 'line 0\nline...e 10\nline 11' == 'line 0\nLINE...E 10\nLINE 11'
E           line 0
E         - LINE 1
E         + line 1
E           line 2
E           line 3
E           line 4...
E         ...Full output truncated, use '-vv' to show
```
<!-- end -->

With `PYTEST_BAZEL_FULL_ASSERTION_DIFFS=1`:

<!-- run: full_assertion_diffs -->
```console
$ bazel test //examples/full_assertion_diffs:full_assertion_diffs_test
//examples/full_assertion_diffs:full_assertion_diffs_test FAILED in <time>
$ cat bazel-testlogs/examples/full_assertion_diffs/full_assertion_diffs_test/test.log
E       AssertionError: assert 'line 0\nline...e 10\nline 11' == 'line 0\nLINE...E 10\nLINE 11'
E           line 0
E         - LINE 1
E         + line 1
E           line 2
E           line 3
E           line 4
E           line 5
E           line 6
E           line 7
E           line 8
E           line 9
E         - LINE 10
E         - LINE 11
E         + line 10
E         + line 11
```
<!-- end -->
