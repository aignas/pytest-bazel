def test_lines():
    got = "\n".join(f"line {i}" for i in range(12))
    assert got == got.replace("line 1", "LINE 1")
