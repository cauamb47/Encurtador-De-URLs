import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_openapi_schema_is_public_and_lists_endpoints():
    response = APIClient().get("/api/schema/")
    assert response.status_code == 200
    paths = response.data["paths"]
    assert "/api/links/" in paths
    assert "/api/auth/token/" in paths
    assert "/api/links/{code}/stats/" in paths


@pytest.mark.django_db
def test_swagger_page_loads():
    assert APIClient().get("/api/docs/").status_code == 200