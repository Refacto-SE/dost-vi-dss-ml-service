# test_example.py


def add(x, y):
    return x + y


def test_add_numbers():
    """Test the add function with basic inputs."""
    result = add(1, 2)
    assert result == 3, "Should be 3"


def test_add_strings():
    """Test the add function with strings (concatenation)."""
    result = add("hello", " world")
    assert result == "hello world", "Should concatenate strings"
