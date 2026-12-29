# Product catalog

## Run

With Docker Compose installed, build and start the app:

```sh
docker compose up --build --wait
```

Open the [catalog](http://localhost:15173/) or [Django admin](http://localhost:15173/admin/). Local admin opens as a catalog maintainer. Stop the app with `docker compose down`.

To override local defaults, copy `.env.example` to `.env`, edit it, and rerun Compose. PostgreSQL uses its database name, user, and password when it first initializes the data directory.

## Seed data

In Django admin, open **Products → Seed sample catalog** to populate an empty catalog. **Reset catalog** asks for confirmation before replacing all catalog data with the samples. **Truncate catalog** asks for confirmation and empties the catalog, ready to seed again.

To seed a fresh database from the command line:

```sh
docker compose exec backend python manage.py loaddata sample_catalog
```

The fixture contains 6 categories, 10 tags, and 100 products entered through admin.

Product search accepts up to 10 filter IDs per request. The category ID and each submitted tag ID count toward the limit, including repeated tags across groups.

## Observability

`GET /api/status/` checks database readiness. Run `docker compose logs -f backend` for JSON request logs with the method, route template, HTTP status, and duration in milliseconds. Query strings are omitted.

## Tests

```sh
docker compose exec backend python manage.py test inventory
```

The tests use a separate PostgreSQL database. To check the frontend build, run `docker compose exec frontend npm run build`.

## AI assistance

Codex generated the Docker setup, Django models and admin, PostgreSQL search queries, catalog API, Svelte UI, sample data, and tests.

## Technical decisions I directed

- I separated catalog maintenance from search so each workflow can define which products are eligible and reuse the same filtering rules.
- I kept search in a dedicated package behind the catalog API so it can become a shared Django app or switch providers without requiring changes from API consumers.
- I chose nested-set categories so buyers can browse a material family across manufacturers. This favors frequent browsing when the category structure changes infrequently.
- I added a stock count so a workflow can find products on hand while the storefront shows the full catalog.
- I chose PostgreSQL full-text search to rank results by relevance and asked for prefix matching so typing `connect` finds `connector`.
- I chose AND within a tag group and OR between groups so buyers can specify alternatives.
- I kept the Svelte UI minimal so buyers can refine a search on one page. Results update as they type, tag choices follow the selected category, and more products load as they scroll.
- I capped each response at 20 products to bound the data loaded per request. I also moved local admin provisioning to startup so opening admin only requires a maintainer lookup.
- I chose Docker Compose so the app runs with one command and asked for separate model, filter, and API tests so failures are easier to trace.
