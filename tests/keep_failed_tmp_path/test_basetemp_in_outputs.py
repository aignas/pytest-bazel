import os
from pathlib import Path

import pytest

from pytest_bazel._impl.config import _pytest_version


@pytest.mark.skipif("BAZEL_TEST" not in os.environ, reason="needs bazel test")
@pytest.mark.skipif(
    _pytest_version() < (7, 3), reason="tmp_path_retention_policy needs pytest 7.3"
)
def test_tmp_path_is_in_undeclared_outputs(tmp_path):
    outputs = Path(os.environ["TEST_UNDECLARED_OUTPUTS_DIR"]).resolve()
    assert outputs in tmp_path.resolve().parents


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
