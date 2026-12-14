---
# The examples that dev/update_docs runs for the `run` blocks below.
pytest_bazel_examples:
  not_loaded:
    target: '//examples/disable_plugin_autoload:not_loaded_test'
    keep: 'error:'
  disable_plugin_autoload:
    target: '//examples/disable_plugin_autoload:disable_plugin_autoload_test'
    keep: 'workers \[|passed'
---

# Loading only the plugins that a test asks for

An opt-in flag, set `PYTEST_BAZEL_DISABLE_PLUGIN_AUTOLOAD=1` to turn it on. It
will be on by default in the next major release.

pytest loads every plugin that is installed, and under bazel that is every
plugin in the `deps` of a test, also the ones that only a dependency needs.
Loading them takes time, e.g. about 160 ms with six common plugins, and a test
then depends on what its deps pull in. With the flag, `pytest_bazel` sets
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, unless it is set already, so a test loads
only the plugins that it names:

* with `-p <module>` in `args`, e.g. `-p xdist.plugin` or `-p pytest_randomly`,
  on any pytest, or with the name of the plugin, e.g. `-p xdist`, on pytest
  8.4+;
* with `PYTEST_PLUGINS` in `env`, which takes the same module names, and on
  pytest 9.2+ the names of the plugins too;
* with `pytest_plugins` in a `conftest.py`.

The env var is passed on to the processes that a test starts, e.g. a pytest
run in a subprocess. The plugins of `pytest_bazel` itself are always loaded.

<!-- source: examples/disable_plugin_autoload/BUILD.bazel -->
```{code-block} starlark
:caption: examples/disable_plugin_autoload/BUILD.bazel

load("@rules_python//python:py_test.bzl", "py_test")

[
    py_test(
        name = name,
        srcs = ["test_ok.py"],
        args = args + ["--numprocesses=2"],
        env = {"PYTEST_BAZEL_DISABLE_PLUGIN_AUTOLOAD": "1"},
        main_module = "pytest_bazel",
        tags = [
            "cpu:2",
            "manual",
        ],
        deps = [
            "//pytest_bazel",
            "@pypi//pytest_xdist",
        ],
    )
    for name, args in {
        # pytest-xdist is not loaded, so `--numprocesses` is unknown.
        "not_loaded_test": [],
        "disable_plugin_autoload_test": [
            "-p",
            "xdist.plugin",
        ],
    }.items()
]
```
<!-- end -->

Without `-p`, pytest-xdist is not loaded:

<!-- run: not_loaded -->
```console
$ bazel test //examples/disable_plugin_autoload:not_loaded_test
//examples/disable_plugin_autoload:not_loaded_test FAILED in <time>
$ cat bazel-testlogs/examples/disable_plugin_autoload/not_loaded_test/test.log
pytest.main(): error: unrecognized arguments: --numprocesses=2
```
<!-- end -->

With `-p xdist.plugin`:

<!-- run: disable_plugin_autoload -->
```console
$ bazel test //examples/disable_plugin_autoload:disable_plugin_autoload_test
//examples/disable_plugin_autoload:disable_plugin_autoload_test PASSED in <time>
$ cat bazel-testlogs/examples/disable_plugin_autoload/disable_plugin_autoload_test/test.log
2 workers [1 item]
============================== 1 passed in <time> ===============================
```
<!-- end -->
