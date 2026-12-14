"""BazelEnv reads the env vars from the mapping it is given."""

from pytest_bazel._impl.main import BazelEnv


def test_construct():
    env = {"BAZEL_TEST": "1"}

    assert BazelEnv(env).env is env
    assert BazelEnv(env=env).env is env


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
