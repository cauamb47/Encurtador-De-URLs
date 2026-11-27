import random
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from links.models import Click, Link

# Chrome aparece mais vezes na lista para ser o navegador mais frequente
BROWSERS = ["Chrome", "Chrome", "Chrome", "Firefox", "Safari", "Edge"]
URLS = [
    "https://github.com/cauamb47",
    "https://docs.djangoproject.com/",
    "https://www.django-rest-framework.org/",
]


class Command(BaseCommand):
    help = "Cria um usuário de demonstração com links e cliques fictícios"

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(username="demo", defaults={"email": "demo@example.com"})
        if created:
            user.set_password("SenhaForte123!")
            user.save()

        now = timezone.now()
        for url in URLS:
            link, _ = Link.objects.get_or_create(owner=user, original_url=url)
            if link.clicks.exists():
                continue  # já tem cliques rodar o comando de novo não duplica nada
            for _ in range(random.randint(15, 60)):
                click = Click.objects.create(link=link, browser=random.choice(BROWSERS), ip_address="127.0.0.1")
                moment = now - timedelta(days=random.randint(0, 13), hours=random.randint(0, 23))
                Click.objects.filter(pk=click.pk).update(clicked_at=moment)

        self.stdout.write(self.style.SUCCESS("Dados criados. Login: demo / SenhaForte123!"))