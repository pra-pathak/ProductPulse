import pytest

from infra.test_database import isolated as fresh_database


@pytest.fixture
def isolated():
    with fresh_database():
        yield
