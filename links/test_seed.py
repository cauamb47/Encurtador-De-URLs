import pytest
from django.core.management import call_command

from .models import Click, Link


@pytest.mark.django_db
def test_seed_demo_creates_data_and_is_idempotent():
    # Rodar o comando duas vezes não pode duplicar links nem cliques
    call_command("seed_demo")
    links, clicks = Link.objects.count(), Click.objects.count()
    assert links == 3
    assert clicks > 0

    call_command("seed_demo")
    assert Link.objects.count() == links
    assert Click.objects.count() == clicks