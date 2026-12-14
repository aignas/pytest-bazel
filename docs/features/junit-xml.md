---
# The examples that dev/update_docs runs for the `run` blocks below.
pytest_bazel_examples:
  junit_xml:
    target: '//examples/junit_xml:junit_xml_test'
    files: ['test.xml']
  subtests_xml:
    target: '//examples/subtests:subtests_test'
    files: ['test.xml']
    keep: '<testsuite |<testcase |<failure '
---

# JUnit XML reports

`pytest_bazel` writes the JUnit XML report to the file bazel asks for, which
bazel shows in `bazel-testlogs` and in the build event protocol. The test
suite is named after the target, so that reports of many targets can be told
apart. A `junit_suite_name` in the pytest config file, or passed with `-o`,
wins, so a config file shared by many targets gives them all the same name.

<!-- source: examples/junit_xml/test_junit_xml.py -->
```{code-block} python
:caption: examples/junit_xml/test_junit_xml.py

def test_ok():
    pass


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
```
<!-- end -->

<!-- run: junit_xml -->
```console
$ bazel test //examples/junit_xml:junit_xml_test
//examples/junit_xml:junit_xml_test PASSED in <time>
$ cat bazel-testlogs/examples/junit_xml/junit_xml_test/test.xml
<testsuites name="pytest tests">
  <testsuite name="//examples/junit_xml:junit_xml_test" errors="0" failures="0" skipped="0" tests="1" time="<time>" timestamp="<timestamp>" hostname="<hostname>">
    <testcase classname="examples.junit_xml.test_junit_xml" name="test_ok" time="<time>" />
  </testsuite>
</testsuites>
```
<!-- end -->

## Subtests

pytest 9.0 adds a `<failure>` to the `<testcase>` of a test for each of its
failed subtests, and counts each subtest as a test of the `<testsuite>`.
`pytest_bazel` names the subtest in the `message` of its `<failure>`, like the
short test summary of pytest, and counts only the `<testcase>`s. The test of
this example is in [annotations](annotations.md).

<!-- run: subtests_xml -->
```console
$ bazel test //examples/subtests:subtests_test
//examples/subtests:subtests_test FAILED in <time>
$ cat bazel-testlogs/examples/subtests/subtests_test/test.xml
  <testsuite name="//examples/subtests:subtests_test" errors="0" failures="1" skipped="0" tests="2" time="<time>" timestamp="<timestamp>" hostname="<hostname>">
    <testcase classname="examples.subtests.test_subtests" name="test_even" time="<time>">
      <failure message="[even] (i=1): assert (1 % 2) == 0">subtests = &lt;_pytest.subtests.Subtests object at 0x<address>&gt;
      <failure message="[even] (i=3): assert (3 % 2) == 0">subtests = &lt;_pytest.subtests.Subtests object at 0x<address>&gt;
      <failure message="contains 2 failed subtests">contains 2 failed subtests</failure>
    <testcase classname="examples.subtests.test_subtests" name="test_ok" time="<time>" />
```
<!-- end -->
