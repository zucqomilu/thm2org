import pytest


@pytest.mark.docs
def test_login_docs_contains_key_sections():
    content = open("README.md").read()

    assert "Authentication" in content
    assert "login" in content
    assert "storage_state.json" in content
    assert "Session expiration" in content
