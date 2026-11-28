# Encurtador de URLs

Um encurtador de links feito com Django e Django REST Framework. Fiz esse projeto para praticar backend de um jeito parecido com o que se vê no trabalho: login com JWT, cache, tarefas em segundo plano, testes automatizados e tudo rodando em Docker.

## O que ele faz

Você cria uma conta, faz login e cria links curtos, tipo `http://localhost:8000/aB3xY9/`. Quem abrir o link curto é redirecionado para o endereço original, sem precisar de conta. Cada acesso é registrado, e dá para ver estatísticas do link: total de cliques, cliques por dia e por navegador.

Algumas regras que implementei:

- Cada usuário só enxerga os próprios links.
- O link pode ter data de expiração.
- Existe limite de requisições (20 por minuto para anônimos, 60 para logados e 5 por minuto em cadastro e login).
- A documentação da API é gerada automaticamente (Swagger).

## Endpoints

| Método | Rota | Precisa de login | O que faz |
|---|---|---|---|
| POST | `/api/auth/register/` | não | cria uma conta |
| POST | `/api/auth/token/` | não | faz login e devolve os tokens |
| POST | `/api/auth/token/refresh/` | não | gera um novo token de acesso |
| GET | `/api/links/` | sim | lista os seus links |
| POST | `/api/links/` | sim | cria um link curto |
| GET | `/api/links/{code}/stats/` | sim | mostra as estatísticas do link |
| GET | `/{code}/` | não | redireciona para a URL original |


## Como funciona por dentro

Quando alguém abre um link curto, o Django primeiro procura o link no Redis. Se não achar, busca no PostgreSQL e guarda no Redis por 5 minutos. Se o link for alterado, o cache dele é apagado.

O clique não é gravado na hora. A requisição só coloca uma tarefa numa fila (também no Redis) e já redireciona a pessoa. Um worker do Celery pega a tarefa e grava o clique no banco. Assim o redirecionamento continua rápido, mesmo que gravar estatística demore.

## Tecnologias

Python, Django, Django REST Framework, SimpleJWT, PostgreSQL, Redis, Celery, Docker e Docker Compose, pytest, GitHub Actions e drf-spectacular (Swagger).

## Como rodar

Você só precisa do Docker Desktop instalado.

```bash
git clone https://github.com/cauamb47/Encurtador-De-URLs.git
cd Encurtador-De-URLs
cp .env.example .env        # no PowerShell: copy .env.example .env
docker compose up --build
```

Os valores do `.env.example` já funcionam em desenvolvimento, não precisa editar nada. As migrações rodam sozinhas na subida.

Com o projeto rodando, abra outro terminal e carregue dados fictícios para ter o que ver:

```bash
docker compose exec web python manage.py seed_demo
```

Depois abra http://localhost:8000/api/docs/, faça login em `POST /api/auth/token/` com o usuário `demo` e a senha `SenhaForte123!`, copie o valor de `access` e cole no botão **Authorize**. A partir daí dá para testar tudo pela própria página.

## Testes

```bash
docker compose run --rm web pytest --cov --cov-report=term-missing
```

## O que ficou de fora

- Não fiz deploy: o projeto roda localmente com Docker.
- Não existe endpoint para editar ou desativar um link (hoje só pelo admin do Django).
- A detecção de navegador é simples, baseada em texto do user agent. Uma biblioteca específica seria mais precisa.
