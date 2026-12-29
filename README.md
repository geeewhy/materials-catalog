# Product catalog

## Run

With Docker Compose installed, build and start the app:

```sh
docker compose up --build --wait
```

Open the [catalog](http://localhost:15173/) or [Django admin](http://localhost:15173/admin/). Local admin opens as a catalog maintainer. Stop the app with `docker compose down`.

## Seed data

Run once on a fresh database, before editing products in admin:

```sh
docker compose exec backend python manage.py loaddata sample_catalog
```

The fixture contains 6 categories, 10 tags, and 20 products entered through admin.

## Tests

```sh
docker compose exec backend python manage.py test inventory
```

The tests use a separate PostgreSQL database. To check the frontend build, run `docker compose exec frontend npm run build`.

## AI assistance

Codex generated the Docker setup, Django models and admin, PostgreSQL search queries, catalog API, Svelte UI, sample data, and tests.
