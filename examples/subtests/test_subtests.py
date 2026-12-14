def test_even(subtests):
    for i in range(4):
        with subtests.test(msg="even", i=i):
            assert i % 2 == 0


def test_ok():
    pass


if __name__ == "__main__":
    import pytest_bazel

    pytest_bazel.main()
