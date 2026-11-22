from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Click, Link
from .utils import parse_browser


@pytest.fixture
def user(django_user_model):
    return django_user_model.objects.create_user(username="ana", password="SenhaForte123!")


@pytest.fixture
def other_user(django_user_model):
    return django_user_model.objects.create_user(username="bia", password="SenhaForte123!")


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def link(user):
    return Link.objects.create(owner=user, original_url="https://example.com")


@pytest.mark.parametrize(
    "user_agent, expected",
    [
        ("Mozilla/5.0 Chrome/120.0 Safari/537.36", "Chrome"),
        ("Mozilla/5.0 Chrome/120.0 Safari/537.36 Edg/120.0", "Edge"),
        ("Mozilla/5.0 Gecko/20100101 Firefox/121.0", "Firefox"),
        ("Mozilla/5.0 (Macintosh) Version/17.0 Safari/605.1.15", "Safari"),
        ("curl/8.0", "Outro"),
    ],
)
def test_parse_browser(user_agent, expected):
    # parametrize roda o mesmo teste para cada par (entrada, resultado esperado)
    assert parse_browser(user_agent) == expected


@pytest.mark.django_db
def test_stats_requires_authentication(link):
    response = APIClient().get(f"/api/links/{link.code}/stats/")
    assert response.status_code == 401


@pytest.mark.django_db
def test_stats_of_link_without_clicks(auth_client, link):
    response = auth_client.get(f"/api/links/{link.code}/stats/")
    assert response.status_code == 200
    assert response.data["total_clicks"] == 0
    assert response.data["clicks_per_day"] == []
    assert response.data["browsers"] == []


@pytest.mark.django_db
def test_stats_counts_clicks_by_browser(auth_client, link):
    for browser in ["Chrome", "Chrome", "Firefox"]:
        Click.objects.create(link=link, browser=browser)
    response = auth_client.get(f"/api/links/{link.code}/stats/")
    assert response.status_code == 200
    assert response.data["total_clicks"] == 3
    assert response.data["browsers"] == [
        {"browser": "Chrome", "total": 2},
        {"browser": "Firefox", "total": 1},
    ]


@pytest.mark.django_db
def test_stats_groups_clicks_by_day(auth_client, link):
    # clicked_at é auto_now_add, então voltamos 2 cliques no tempo com update()
    two_days_ago = timezone.now() - timedelta(days=2)
    for _ in range(2):
        click = Click.objects.create(link=link, browser="Chrome")
        Click.objects.filter(pk=click.pk).update(clicked_at=two_days_ago)
    Click.objects.create(link=link, browser="Chrome")  # 1 clique hoje

    response = auth_client.get(f"/api/links/{link.code}/stats/")
    assert [d["total"] for d in response.data["clicks_per_day"]] == [2, 1]


@pytest.mark.django_db
def test_user_cannot_see_stats_of_other_users_link(auth_client, other_user):
    other_link = Link.objects.create(owner=other_user, original_url="https://alheio.com")
    response = auth_client.get(f"/api/links/{other_link.code}/stats/")
    assert response.status_code == 404