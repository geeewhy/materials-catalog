# Product catalog

Start the local Django, Svelte and PostgreSQL environment with Docker and the Compose plugin.

```sh
docker compose up --build --wait
```

Open [the catalog](http://localhost:15173) or [Django admin](http://localhost:15173/admin/). Local Compose opens admin directly as a catalog maintainer. To use password login, set `LOCAL_ADMIN_PASSTHROUGH=0` in .env, run `docker compose up -d`, and create a user with `docker compose exec backend python manage.py createsuperuser`. Migrations run at startup. PostgreSQL data persists in the ignored .local/postgres directory. Stop the services with `docker compose down`.

Run the frontend build with `docker compose exec frontend npm run build` and Django checks with `docker compose exec backend python manage.py check`. Run the catalog regression tests with `docker compose exec backend python manage.py test inventory`. They load the sample catalog into a temporary PostgreSQL test database.

## Sample catalog

On a fresh database, load the catalog entered through Django admin:

```sh
docker compose exec backend python manage.py loaddata sample_catalog
```

The fixture contains 6 categories, 10 tags and 20 products. Load it before making catalog edits because fixture IDs identify existing records. To exercise search, select **Conduit fittings**, enter **compression**, and select **Outdoor** and **Steel**. Add **Corrosion-resistant** as an alternative. This returns four products, including the stainless EMT coupling only once.

## Description search

PostgreSQL matches all meaningful words in the query against product descriptions using English stemming. Word order is flexible. A final alphanumeric word matches by prefix, so typing `connect` finds `connector`. For example, `couplings compression` matches “compression coupling”. Results sort by relevance, then product name and ID. Browsing without a description query sorts by name and ID. A GIN expression index supports the description lookup.

## Category hierarchy

Categories use nested sets by default. The parent foreign key records the immediate parent, and django-mptt maintains the bounds for subtree lookups. The category filter is designed to include the selected category and all descendants.

## Extra mile

Each product tracks total units on hand in a nonnegative stock field. Maintainers can edit the count in Django admin. New products start at zero.

## AI assistance

Codex generated the initial local development scaffold, including Compose, Dockerfiles, Django configuration and readiness endpoint, Svelte status page, proxy configuration and setup instructions. Codex also generated the tag model and product relationship, search queries and API, catalog filter UI, sample catalog entries and search regression tests.

Codex also added the Category model, initial migration and admin registration using django-mptt for the category hierarchy. Codex added the Product model, stock field, migration and product admin.

Codex implemented the local admin passthrough for the Compose demo.
