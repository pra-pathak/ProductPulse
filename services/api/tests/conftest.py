import pytest

from infra.test_database import isolated as fresh_database


@pytest.fixture(scope="module")
def isolated():
    with fresh_database():
        yield
